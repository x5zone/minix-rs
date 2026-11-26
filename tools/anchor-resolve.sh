#!/usr/bin/env bash
# anchor-resolve.sh — 解析/校验文档中的符号锚点（todo_plan.md D5 改写落地）
#
# 锚点约定（正典 `[symbol](path)`；旧反引号形态保留兼容，规则源 AGENTS.md / L0.md / D-002 / D-132）：
#   新正典: [symbol](path) —— 可见文本只写符号名（无冒号），路径只在链接目标；
#           工具内部转成 path:auto NAME，按文件类型逐 kind 解析。
#   兼容  : path:fn NAME | path:struct Name | path:enum Name | path:trait Name
#          | path:const NAME | path:static NAME | path:type Alias
#          同名方法歧义加 impl 限定：path:impl Type::method（迁移产物也接受 path:fn Type::method）
#          impl 块锚点：path:impl <签名子串>
#   C    : path.c:func | path.h:struct name | path:NAME（函数/结构体/宏，启发式）
#   行号 : 只允许工具派生后缀 `（Lnnn，工具生成）`，禁止手工维护
#
# 判定（与规则同步）：
#   0 定义 → ZERO-DEF（按 P0-fact 处理：符号消失/改名）
#   多定义 → MULTI-DEF（要求文档补 impl Type::method 限定，工具不加特例）
#
# 用法：
#   tools/anchor-resolve.sh --check DOC.md [DOC.md ...]   # 校验符号锚点（默认模式）
#   tools/anchor-resolve.sh --extract DOC.md              # 仅列出识别到的锚点（调试用）
#   tools/anchor-resolve.sh --self-test                   # 内置正/反例自测，exit 0 = 通过
#
# 退出码：0 = 全部锚点解析通过；1 = 存在 ZERO-DEF/MULTI-DEF；2 = 用法/环境错误
#
# 局限（有意为之，见 D5 执行注意）：
#   - C 侧用启发式（非缩进、非 ";" 结尾的 NAME( 行）；歧义一律报 MULTI-DEF，不加特例。
#   - 宏生成的 Rust 项可能 0 定义误报；按规则登记为"待补限定/待豁免"，不静默放过。

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"

MODE="check"
DOCS=()

usage() { echo "Usage: $0 --check DOC.md [...] | --extract DOC.md | --self-test" >&2; exit 2; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --check)     MODE="check"; shift ;;
    --extract)   MODE="extract"; shift ;;
    --self-test) MODE="self-test"; shift ;;
    -h|--help)   usage ;;
    -*) echo "Unknown option: $1" >&2; usage ;;
    *) DOCS+=("$1"); shift ;;
  esac
done

# 转义正则元字符（名字限定为标识符+少量结构字符，其余按字面匹配）
esc_re() { printf '%s' "$1" | sed -e 's/[][\.*^$()+?{|}\\]/\\&/g'; }

# ---------------------------------------------------------- resolution 原语

# OK:<line> | ZERO | MULTI:<l1,l2,...>
verdict() { # $1 = 空格分隔的命中行号列表
  local hits="$1"
  hits="${hits% }"
  if [ -z "$hits" ]; then echo "ZERO"; return; fi
  local n
  n=$(printf '%s' "$hits" | wc -w)
  if [ "$n" -gt 1 ]; then echo "MULTI:$(printf '%s' "$hits" | tr ' ' ',')"; else echo "OK:$hits"; fi
}

resolve_rust_item() { # FILE KIND NAME
  local file="$1" kind="$2" name="$3"
  local n; n="$(esc_re "$name")"
  local pat
  case "$kind" in
    fn)     pat='^[[:space:]]*(pub(\([^)]*\))?[[:space:]]+)?(default[[:space:]]+)?(const[[:space:]]+)?(unsafe[[:space:]]+)?(async[[:space:]]+)?(extern[[:space:]]+("[^"]*")?[[:space:]]+)?fn[[:space:]]+'"${n%%::*}"'($|[(<;[:space:]])' ;;
    struct) pat='^[[:space:]]*(pub(\([^)]*\))?[[:space:]]+)?struct[[:space:]]+'"${n%%::*}"'($|[(;{[:space:]:])' ;;
    enum)   pat='^[[:space:]]*(pub(\([^)]*\))?[[:space:]]+)?enum[[:space:]]+'"${n%%::*}"'($|[(;{[:space:]:])' ;;
    trait)  pat='^[[:space:]]*(pub(\([^)]*\))?[[:space:]]+)?(unsafe[[:space:]]+)?(auto[[:space:]]+)?trait[[:space:]]+'"${n%%::*}"'($|[(;{[:space:]:])' ;;
    const)  pat='^[[:space:]]*(pub(\([^)]*\))?[[:space:]]+)?const[[:space:]]+'"$(esc_re "${n%%::*}")"'($|[:;=[:space:]])' ;;
    static) pat='^[[:space:]]*(pub(\([^)]*\))?[[:space:]]+)?static[[:space:]]+(mut[[:space:]]+)?'"$(esc_re "${n%%::*}")"'($|[:;=[:space:]])' ;;
    type)   pat='^[[:space:]]*(pub(\([^)]*\))?[[:space:]]+)?type[[:space:]]+'"$n"'($|[=;[:space:]])' ;;
    *) echo "ZERO"; return ;;
  esac
  verdict "$(grep -nE "$pat" "$file" 2>/dev/null | cut -d: -f1 | tr '\n' ' ' || true)"
}

resolve_rust_method() { # FILE TYPE METHOD —— 在 impl Type 块内找 fn method
  local file="$1" typ="$2" method="$3"
  awk -v typ="$typ" -v method="$method" '
    {
      if ($0 ~ /^[[:space:]]*impl([^[:alnum:]_]|$)/) { in_impl = ($0 ~ typ) ? 1 : 0; depth = 0 }
      else if (in_impl) {
        if ($0 ~ /^[[:space:]]*(pub(\([^)]*\))?[[:space:]]+)?(const[[:space:]]+)?(unsafe[[:space:]]+)?(async[[:space:]]+)?fn[[:space:]]/) {
          line = $0
          sub(/^[[:space:]]*/, "", line)
          n = split(line, words, /[[:space:]]+/)
          for (i = 1; i <= n; i++) if (words[i] == "fn") { fname = words[i+1]; break }
          sub(/\(.*/, "", fname)
          if (fname == method) print NR
        }
      }
    }
  ' "$file" | tr '\n' ' '
}

resolve_rust_impl() { # FILE SIGNATURE-SUBSTRING
  local file="$1" sig="$2"
  grep -nE "^impl\b.*$(esc_re "$sig")" "$file" 2>/dev/null | cut -d: -f1 | tr '\n' ' ' || true
}

resolve_c() { # FILE NAME —— C 启发式（限定定义形态，排除注释行/宏调用/.S 宏使用）：
  #  1) #define NAME          2) struct|enum|union 定义行（排除指针返回类型行与函数签名行）
  #  3) "返回类型 NAME(" 且不以 ";" 结尾；或跨行返回类型风格：NAME( 顶格且下一行以 "{" 开头
  #  4) 结构体成员声明 <类型> NAME;、typedef 收尾行 `} NAME;`、单行 `typedef ... NAME;`
  #  .S/.asm 只认 "NAME:" 标签。NAME(...) 顶格且下一行非 "{" 视为宏调用，不算定义。
  local file="$1" name="$2"
  awk -v name="$name" '
    NR == FNR { lines[FNR] = $0; total = FNR; next }
    {
      line = $0
      if (line !~ ("(^|[^A-Za-z0-9_])" name "([^A-Za-z0-9_]|$)")) next
      if (line ~ /^[[:space:]]*(\/\*|\*)/) next
      if (line ~ ("^#[[:space:]]*define[[:space:]]+" name "([^A-Za-z0-9_]|$)")) { print FNR; next }
      if (FILENAME ~ /\.(S|asm)$/) {
        if (line ~ ("^" name ":")) { print FNR }
        # ENTRY/NENTRY/ASENTRY/_ENTRY 宏定义（07 篇取证：__switch_address_space、
        # reload_cr3 均为 ENTRY 形式，曾被判 ZERO-DEF——宏展开后的标签在预处理的
        # 源文件里不存在，只认 NAME: 标签会漏掉全部宏入口）。
        else if (line ~ ("(^|[^A-Za-z0-9_])(_ENTRY|ENTRY|NENTRY|ASENTRY)[[:space:]]*\\(" name "[,)]")) { print FNR }
        next
      }
      if (line ~ ("^(extern[[:space:]]+)?(typedef[[:space:]]+)?(struct|enum|union)([^A-Za-z0-9_]|$)")) {
        # 只认“定义行”，不认函数返回类型行。反例（2026-10-08 Round 4 取证）：
        # `struct dmap *` 是 get_dmap_by_major 的返回类型，曾被当作 dmap 的第二个定义
        # → 假 MULTI-DEF（`dmap.c:dmap` 报 22/264/317 三处）。
        # 注意：命中的行不能整行 `next`——`struct dmap *get_dmap_by_endpt(...)` 这类
        # “返回类型 + 函数名同行”的定义要靠下面的函数规则收，跳过会造成假 ZERO-DEF。
        if (!(line ~ /\*[[:space:]]*$/) && !(line ~ /\(/ && line !~ /{/)) { print FNR; next }
      }
      # 结构体/联合体成员声明：<类型> NAME;（NAME 为声明符末标识符；容忍数组与行尾注释）
      # 与 typedef 收尾行 `} NAME;`——成员名与 typedef 名是文档最常用的精确锚点形态；
      # 旧实现只索引函数/结构体/宏，把它们一律判 ZERO-DEF（假 P0，2026-10-08 取证）。
      if (line ~ ("^[[:space:]]+[A-Za-z_][A-Za-z0-9_[:space:]]*[[:space:]*]+" name "[[:space:]]*(\\[[^]]*\\])?;[[:space:]]*(/\\*.*)?$")) { print FNR; next }
      if (line ~ ("^[[:space:]]*}[[:space:]]*" name "[[:space:]]*;")) { print FNR; next }
      # 单行 typedef：`typedef int32_t sockid_t;`（Round 4 取证：sockid_t 曾被判 ZERO-DEF；
      # 旧实现只收 `} NAME;` 收尾形态，漏单行 typedef）。
      if (line ~ ("^[[:space:]]*typedef[[:space:]].*[^A-Za-z0-9_]" name "[[:space:]]*;[[:space:]]*(/\\*.*)?$")) { print FNR; next }
      if (line ~ ("^[^[:space:]].*[^A-Za-z0-9_]" name "[[:space:]]*[(]") && line !~ /;[[:space:]]*$/) { print FNR; next }
      if (line ~ ("^" name "[[:space:]]*[(]") && line !~ /;[[:space:]]*$/) {
        # 跨行签名：Minix3 常见「返回类型单独一行 + NAME( 顶格 + 参数续行数行 + {」，
        # 只看下一行会漏判（如 cdev.c 的 cdev_io：280 行签名、281 行参数续行、282 行才 {）。
        # 往后最多看 6 行，遇到 { 即认定为定义；遇到 ; 或 } 则判为宏调用/非定义。
        for (look = FNR + 1; look <= FNR + 6 && look <= total; look++) {
          nl = lines[look]
          if (nl ~ /^[[:space:]]*[{]/) { print FNR; break }
          if (nl ~ /[;}][[:space:]]*$/) { break }
        }
      }
      if (0) { print FNR; next }
    }
  ' "$file" "$file" | tr '
' ' '
}

# ---------------------------------------------------------- extraction

# 输出 "DOC\tLINE\tANCHOR"；fenced 代码块（``` / ~~~）内不识别（是代码内容，不是引用）
extract_anchors() {
  local doc="$1"
  awk -v doc="$doc" '
    BEGIN { infence = 0 }
    /^[[:space:]]*(```|~~~)/ { infence = !infence; next }
    infence { next }
    {
      line = $0
      gsub(/https?:\/\/[^ )`]+/, "", line)
      # 关键字形态：path:(fn|struct|enum|trait|const|static|type|impl) 后跟非空白
      s = line
      while (match(s, /[A-Za-z0-9_./-]+\.(rs|c|h|S|asm|ld):(fn|struct|enum|trait|const|static|type|impl)[[:space:]]+[^`（）()]+/)) {
        a = substr(s, RSTART, RLENGTH)
        sub(/[[:space:]]+$/, "", a)
        print doc "\t" NR "\t" a
        s = substr(s, RSTART + RLENGTH)
      }
      # 新正典形态：[symbol](path) —— 可见文本是符号名，路径只在链接目标。
      # 统一转成内部 `path:auto symbol`，由下方 auto 分支按文件类型解析。
      s = line
      while (match(s, /\[[A-Za-z_][A-Za-z0-9_:]*\]\([A-Za-z0-9_.//-]+\.[A-Za-z0-9]+\)/)) {
        a = substr(s, RSTART, RLENGTH)
        sym = substr(a, 2, index(a, "]") - 2)
        p = substr(a, index(a, "(") + 1, RLENGTH - index(a, "(") - 1)
        # 带 :: 的限定名映射成 impl 锚点，与旧形态 path:impl Type::method 等价。
        if (index(sym, "::") > 0) print doc "\t" NR "\t" p ":impl " sym
        else print doc "\t" NR "\t" p ":auto " sym
        s = substr(s, RSTART + RLENGTH)
      }
      # C 裸名形态：path.c:NAME / path.h:NAME / path.S:NAME
      s = line
      while (match(s, /[A-Za-z0-9_./-]+\.(c|h|S):[A-Za-z_][A-Za-z0-9_]*/)) {
        a = substr(s, RSTART, RLENGTH)
        after = substr(s, RSTART + RLENGTH, 30)
        if (after !~ /^[[:space:]]*(fn|struct|enum|trait|const|static|type|impl)[[:space:]]/) {
          print doc "\t" NR "\t" a
        }
        s = substr(s, RSTART + RLENGTH)
      }
    }
  ' "$doc"
}

# ---------------------------------------------------------- self-test

do_self_test() {
  local ft="tools/.anchor-resolve-selftest"
  rm -rf "$ft"; mkdir -p "$ft"
  trap 'rm -rf "$ft"' EXIT

  cat > "$ft/lib.rs" <<'EOF'
pub const MAX_TICKS: u64 = 100;

pub struct Clock {
    pub ticks: u64,
}

impl Clock {
    pub fn reset(&mut self) {
        self.ticks = 0;
    }
}

pub struct Timer;

impl Timer {
    pub fn reset(&mut self) {
    }
}

pub fn clock_init() {
    let _ = MAX_TICKS;
}
EOF

  cat > "$ft/clock.c" <<'EOF'
#include <minix.h>

typedef struct {
    int ticks;
} clock_info;

struct clock_state {
    int running;
    long counter;		/* 成员：带行尾注释 */
};

/* 返回类型行不是定义：曾被当作 clock_state 的第二个定义（假 MULTI-DEF）。 */
struct clock_state *clock_get(void);

#define CLOCK_FREQ 60

void clock_init(void)
{
    int x = CLOCK_FREQ;
}
EOF

  cat > "$ft/doc.md" <<'EOF'
正文引用 `ft/lib.rs:fn clock_init` 应解析。
带工具派生后缀 `ft/lib.rs:struct Clock（L6，工具生成）` 应解析。
impl 限定方法 `ft/lib.rs:impl Clock::reset` 应解析。
impl 块锚点 `ft/lib.rs:impl Clock` 应解析。
C 函数 `ft/clock.c:clock_init` 应解析。
C 结构体 `ft/clock.c:clock_state` 应解析（返回类型行 `struct clock_state *` 不算第二定义）。
C 结构体成员 `ft/clock.c:counter` 应解析。
C typedef 名 `ft/clock.c:clock_info` 应解析。
fenced 块内的伪锚点不会被抓取：
```
ft/lib.rs:fn vanishing_in_fence
```
坏符号 `ft/lib.rs:fn vanishing_fn` 期望 ZERO-DEF。
裸同名方法 `ft/lib.rs:fn reset` 期望 MULTI-DEF（要求补 impl 限定）。
EOF

  # 关键：fixture 的路径前缀是 ft/，校验时从仓库根看是 tools/.anchor-resolve-selftest/…
  # 因此 --check 跑在临时 chdir 不可行；直接把 doc 里的 ft/ 前缀写成相对 PROJECT_ROOT 的路径再校验。
  sed -i "s|ft/|tools/.anchor-resolve-selftest/|g" "$ft/doc.md"

  local out rc=0
  out="$("$0" --check "$ft/doc.md" 2>&1)" && rc=0 || rc=$?

  if [ "$rc" -ne 1 ]; then
    echo "SELF-TEST FAIL: 期望 exit 1（存在 ZERO-DEF/MULTI-DEF），实际 exit $rc" >&2
    echo "$out" >&2
    exit 1
  fi
  local zero multi resolved fenced
  zero=$(echo "$out" | grep -c "ZERO-DEF" || true)
  multi=$(echo "$out" | grep -c "MULTI-DEF" || true)
  resolved=$(echo "$out" | grep -c "→ resolved" || true)
  fenced=$(echo "$out" | grep -c "vanishing_in_fence" || true)
  if [ "$zero" -ne 1 ] || [ "$multi" -ne 1 ] || [ "$resolved" -ne 8 ] || [ "$fenced" -ne 0 ]; then
    echo "SELF-TEST FAIL: resolved=$resolved zero=$zero multi=$multi fenced=$fenced（期望 8/1/1/0）" >&2
    echo "$out" >&2
    exit 1
  fi

  printf '无锚点的干净正文，应 exit 0。\n' > "$ft/clean.md"
  if ! "$0" --check "$ft/clean.md" >/dev/null 2>&1; then
    echo "SELF-TEST FAIL: 无锚点文档应 exit 0" >&2
    exit 1
  fi

    # ── 第四组：两类假 P0 的真实现场（2026-10-08 全量干跑发现）──
  #   pipe.c 在 minix3 里有两份（libc/sys 与 servers/vfs），裸文件名曾被判「文件不存在」；
  #   cdev.c 的 cdev_io 是跨行签名（返回类型独占一行 + 参数续行），曾被判「符号不存在」。
  #   夹具直接指向真实 C 源，不造临时文件——因为 basename 索引只覆盖 minix3/ 与 os/。
  cat > "$ft/f-realanchors.md" <<'EOF'
裸文件名重名：`pipe.c:pipe_suspend` 应消歧到 servers/vfs 那份。
跨行签名：`cdev.c:cdev_io` 应识别为定义。
EOF
  out4="$("$0" --check "$ft/f-realanchors.md" 2>&1 || true)"
  if printf '%s' "$out4" | grep -q "pipe_suspend → ZERO-DEF"; then
    echo "SELF-TEST FAIL: 裸文件名重名仍被判 ZERO-DEF（索引未收重名文件）" >&2
    printf '%s
' "$out4" | grep pipe_suspend >&2; exit 1
  fi
  if printf '%s' "$out4" | grep -q "cdev_io → ZERO-DEF"; then
    echo "SELF-TEST FAIL: 跨行签名仍被判 ZERO-DEF（只看下一行）" >&2
    printf '%s
' "$out4" | grep cdev_io >&2; exit 1
  fi
  printf '%s' "$out4" | grep -q "pipe_suspend" || { echo "SELF-TEST FAIL: 夹具锚点未被抽取" >&2; exit 1; }

  # ── 第五组：.S 的 ENTRY 宏入口（07 篇取证：只认 NAME: 标签漏掉全部宏入口）──
  #   夹具直接指向真实源：klib.S 的 __switch_address_space 以 ENTRY(...) 定义。
  cat > "$ft/f-symanchor.md" <<'EOF'
汇编宏入口：`minix3/minix/kernel/arch/i386/klib.S:__switch_address_space` 应识别为定义。
EOF
  out5="$("$0" --check "$ft/f-symanchor.md" 2>&1 || true)"
  if printf '%s' "$out5" | grep -q "__switch_address_space → ZERO-DEF"; then
    echo "SELF-TEST FAIL: .S 的 ENTRY 宏入口仍被判 ZERO-DEF" >&2
    printf '%s
' "$out5" | grep switch_address_space >&2; exit 1
  fi
  printf '%s' "$out5" | grep -q "__switch_address_space → resolved" || { echo "SELF-TEST FAIL: .S ENTRY 锚点未被解析" >&2; exit 1; }

rm -rf "$ft"   # 显式清理：下方主流程另有 trap ... EXIT 会覆盖自测里设的 trap
echo "SELF-TEST PASS（resolved=8 含 fenced 排除与返回类型行反例, ZERO-DEF=1, MULTI-DEF=1, 无锚点=exit0; 另含跨行签名识别用例）"
  trap - EXIT
}

if [ "$MODE" = "self-test" ]; then do_self_test; exit 0; fi
[ ${#DOCS[@]} -gt 0 ] || usage

# ---------------------------------------------------------- main

# basename 索引（唯一名 → 全路径；重名不收录——与 anchor-migrate 同一唯一性守卫）
IDXFILE="$(mktemp)"
# 全量 basename 索引（不再只留全局唯一者）：重名文件交由下方按符号定义消歧。
# 此前只收录唯一 basename，导致 minix3/minix/servers/vfs/pipe.c 这类重名文件被丢弃，
# 裸文件名锚点直接掉进「文件不存在 → 按 P0-fact 处理」分支——歧义被当成不存在，是假 P0 制造机。
find minix3 os -type f \( -name '*.rs' -o -name '*.c' -o -name '*.h' -o -name '*.S' -o -name '*.asm' -o -name '*.ld' \) 2>/dev/null \
  | awk -F/ '{ print $NF "\t" $0 }' | sort > "$IDXFILE"

grand_total=0; grand_resolved=0; grand_zero=0; grand_multi=0
tmp_all="$(mktemp)"
trap 'rm -f "$tmp_all" "$IDXFILE"' EXIT

for doc in "${DOCS[@]}"; do
  [ -f "$doc" ] || { echo "Not a file: $doc" >&2; exit 2; }
  extract_anchors "$doc" >> "$tmp_all"
done

if [ "$MODE" = "extract" ]; then cat "$tmp_all"; exit 0; fi

while IFS=$'\t' read -r doc dline anchor; do
  [ -n "$anchor" ] || continue
  grand_total=$((grand_total + 1))
  clean="$(printf '%s' "$anchor" | sed -e 's/（L[0-9]+，工具生成）.*$//' -e 's/`//g' -e 's/[[:space:]]*$//')"
  path="${clean%%:*}"
  rest="${clean#*:}"
  # 名字清洗：剥尾部非标识符字符（正则前瞻吃进的 , | ] 等），并裁到首个合法标识符
  case "$rest" in
    fn\ *|struct\ *|enum\ *|trait\ *|const\ *|static\ *|type\ *|impl\ *)
      kind="${rest%% *}"; nm="${rest#* }"
      ident="$(printf '%s' "$nm" | grep -oE '^[A-Za-z_][A-Za-z0-9_]*' || true)"
      if [ -z "$ident" ] || [ "$ident" = "$kind" ]; then
        echo "$doc:$dline: $anchor → SKIP（锚点名不是合法标识符：$nm）"
        grand_total=$((grand_total - 1))
        continue
      fi
      rest="$kind $ident"
      ;;
  esac

  file=""
  resolve_note=""
  [ -f "$path" ] && file="$path"
  if [ -z "$file" ]; then
    # 裸文件名回退：按 basename 查全量索引；多命中时用「符号定义落在哪个文件」消歧
    base="$(printf '%s' "$path" | sed 's|.*/||')"
    cands="$(awk -F'\t' -v b="$base" '$1 == b { print $2 }' "$IDXFILE" | sort -u)"
    ncand="$(printf '%s\n' "$cands" | grep -c . || true)"
    if [ "${ncand:-0}" -eq 0 ]; then
      echo "$doc:$dline: $anchor → ZERO-DEF（文件不存在：$path）→ 按 P0-fact 处理"
      grand_zero=$((grand_zero + 1))
      continue
    fi
    # 取锚点里的符号名（形如 fn X / struct X / 裸 C 名）用于消歧
    sym="${rest#* }"; [ "$sym" = "$rest" ] && sym="$rest"
    case "$rest" in
      fn\ *|struct\ *|enum\ *|trait\ *|const\ *|static\ *|type\ *) sym="${rest#* }" ;;
    esac
    sym="$(printf '%s' "$sym" | grep -oE '^[A-Za-z_][A-Za-z0-9_]*' || true)"
    if [ "$ncand" -eq 1 ]; then
      file="$cands"
      resolve_note="（裸文件名按全树唯一命中解析为 $file）"
    else
      hitfile=""; nhi=0
      while IFS= read -r c; do
        [ -n "$c" ] || continue
        case "$c" in
          *.rs) h=""; [ -n "$sym" ] && h="$(resolve_rust_item "$c" "$(printf '%s' "${rest%% *}" | sed 's/^fn$/fn/')" "$sym" 2>/dev/null || true)" ;;
          *)    h=""; [ -n "$sym" ] && h="$(resolve_c "$c" "$sym" 2>/dev/null || true)" ;;
        esac
        if [ -n "$h" ]; then hitfile="$c"; nhi=$((nhi + 1)); fi
      done <<< "$cands"
      if [ "$nhi" -eq 1 ]; then
        file="$hitfile"
        resolve_note="（$ncand 个同名文件，按符号 $sym 的定义唯一消歧到 $file）"
      elif [ "$nhi" -gt 1 ]; then
        echo "$doc:$dline: $anchor → MULTI-DEF（$ncand 个同名文件里 $nhi 个含该符号定义，锚点须写全路径消歧）→ 补限定"
        grand_multi=$((grand_multi + 1))
        continue
      else
        echo "$doc:$dline: $anchor → ZERO-DEF（$ncand 个同名文件里都没有符号 $sym 的定义）→ 按 P0-fact 处理"
        grand_zero=$((grand_zero + 1))
        continue
      fi
    fi
    clean="$(printf '%s' "$clean" | sed "s|^$path|$file|")"
    path="$file"
    rest="${clean#*:}"
  fi

  result=""; label=""
  case "$rest" in
    auto\ *)
      # [symbol](path) 的形态：不写 kind，按文件类型逐个 kind 尝试，恰好命中才通过。
      name="${rest#auto }"
      if [[ "$file" == *.rs ]]; then
        result=""
        for k in fn struct enum trait const static type; do
          h="$(resolve_rust_item "$file" "$k" "$name" 2>/dev/null || true)"
          case "$h" in OK:*|MULTI:*) result="$h"; break ;; esac
        done
        [ -z "$result" ] && result="ZERO"
        label="auto $name"
      else
        result="$(verdict "$(resolve_c "$file" "$name")")"
        label="$name (C)"
      fi
      ;;
    impl\ *)
      sig="${rest#impl }"
      if [[ "$sig" == *"::"* ]]; then
        hits="$(resolve_rust_method "$file" "${sig%%::*}" "${sig#*::}")"
        label="impl ${sig%%::*}::${sig#*::}"
      else
        hits="$(resolve_rust_impl "$file" "$sig")"
        label="impl $sig"
      fi
      [ -n "$hits" ] && result="$(verdict "$hits")" || result="ZERO"
      ;;
    fn\ *|struct\ *|enum\ *|trait\ *|const\ *|static\ *|type\ *)
      kind="${rest%% *}"; name="${rest#* }"
      if [[ "$file" == *.rs ]]; then
        if [[ "$name" == *"::"* ]]; then
          hits="$(resolve_rust_method "$file" "${name%%::*}" "${name#*::}")"
          [ -n "$hits" ] && result="$(verdict "$hits")" || result="ZERO"
        else
          result="$(resolve_rust_item "$file" "$kind" "$name")"
        fi
      else
        result="$(verdict "$(resolve_c "$file" "$name")")"
      fi
      label="$kind $name"
      ;;
    *)
      if [[ "$file" == *.rs ]]; then
        echo "$doc:$dline: $anchor → SKIP（Rust 裸名锚点不在校验范围，改用 fn/struct/... 前缀）"
        grand_total=$((grand_total - 1))
        continue
      fi
      result="$(verdict "$(resolve_c "$file" "$rest")")"
      label="$rest (C)"
      ;;
  esac

  case "$result" in
    OK:*)
      grand_resolved=$((grand_resolved + 1))
      echo "$doc:$dline: $anchor → resolved @ $path:${result#OK:}（$label）"
      ;;
    ZERO)
      grand_zero=$((grand_zero + 1))
      echo "$doc:$dline: $anchor → ZERO-DEF（符号不存在/已改名：$label in $path）→ 按 P0-fact 处理"
      ;;
    MULTI:*)
      grand_multi=$((grand_multi + 1))
      echo "$doc:$dline: $anchor → MULTI-DEF（${path} 行 ${result#MULTI:}）→ 补 impl Type::method 限定（$label）"
      ;;
  esac
done < "$tmp_all"

echo "----"
echo "anchors=$grand_total resolved=$grand_resolved zero-def=$grand_zero multi-def=$grand_multi"
# 0 锚点守卫（Round2 暴露）：正文若本应引代码却抽到 0 锚，多半是 Rust 锚点写成了裸 path.rs:Symbol
# （本工具只抽 path.rs:fn|struct|... Name 与 C path.c:Symbol）。写 stderr、不改退出码。
if [ "$grand_total" -eq 0 ]; then
  echo "ℹ 未抽到任何锚点：若正文确有代码引用，请确认 Rust 锚点用了 keyword 形态 \`path.rs:fn|struct|trait|type|const Name\`——裸 \`path.rs:Symbol\` 不会被抽取（会造成 0 锚却误判干净）。" >&2
fi
[ "$grand_zero" -eq 0 ] && [ "$grand_multi" -eq 0 ] && exit 0
exit 1
