#!/usr/bin/env bash
# doc-style-lint.sh — 正式文档"过程痕迹"检查（todo_plan.md A2 落地）
#
# 规则来源：prompt/review-rules/review-cmds.md §六 style-bible 第 7/8 条（A1.2）——
#   第 7 条：正式文档只面向读者，过程痕迹（review 编号/日期/修复史/写作策略元注释/流程工具术语）禁止入正文；
#   第 8 条：修复文档用假设性推理或直接正确表述重写，不追加"已修复（Px-y）"式补丁句。
# 存量策略（0.3 默认决策）：对存量只报告不阻断（exit 仍为 1 便于脚本感知，但 CI/门只对 --diff 阻断）；
#   对新增/修改行（--diff）阻断。
#
# 用法：
#   tools/doc-style-lint.sh FILE...            # 全量检查给定文件
#   tools/doc-style-lint.sh --diff [RANGE]     # 只检查新增/修改行；RANGE 传给 git diff（默认 HEAD）
#   tools/doc-style-lint.sh --dir DIR          # 检查目录下所有 .md（跳过 archive/draft/.design 与 meta/design）
#   tools/doc-style-lint.sh --strict           # 额外启用 warning 级规则（默认只报 error 级）
#   tools/doc-style-lint.sh --self-test        # 内置正/反例自测，exit 0 = 自测通过
#
# 退出码：0 = 无 error 级命中；1 = 有 error 级命中；2 = 用法/环境错误
# 输出：{file}:{line}: [{ID}] {message} :: {匹配文本}；--diff 模式先输出被检范围摘要；末尾输出各 ID 计数汇总。
#
# 规则表（A2 任务卡）：
#   SL-1  error   V12-P1-2 式 review 批次编号
#   SL-2  error   FIX-20 式修复条目编号
#   SL-3  error   P1-1 / D-13 / R-05 / W-7 式 issue 编号（不含裸 P0/P1）
#   SL-4  error   正文日期 20XX-XX-XX（`> **创建**:` / `> **重写**:` 行豁免）
#   SL-5  error   修复史叙事（旧文档/旧版/已修复/修复前/原实现/旧实现/前版/原先；不含裸"最初/曾经"）
#   SL-6  error   写作策略元注释（本表不列/本文档不展开/不替…抢/论证归属/写作策略/文档维护者）
#   SL-7  error   review 工具术语（scan.md/STATE.md/VERIFY-CHECK/Pattern #N/模式 N/Gate X/反查维度）
#   SL-5b warning 最初/曾经/后来（合法的 C 历史叙述人工判断；仅 --strict 报告）
#   SL-8  warning 裸优先级词 P0/P1/P2（仅 --strict 报告）
#   SL-9  error   孤立坐标注释：/* 33 */、/* 455 — utility.c:44 */（括号内除数字与分隔符外无讲解）
#   SL-10 warning 坐标与讲解同框 /* 16: 进程标志 */（建议拆出数字），以及正文里的工具派生行号提示
#   SL-11 error   工单号/过程标记入正文：fixNN、续-N、首亮、（…现场/取证/工单/bagging）（含代码围栏内；Round1 F 回归暴露）
#                 （L123，工具生成）（仅 --strict 报告；底账抽取工具落地后升为阻断，见 style-bible 硬裁决）
#   SL-12 error   直译/生造词（腿/接缝/射程/关在低地址等；词表 prompt/review-rules/forbidden-words.tsv，
#                 两列：词、替代建议；加词不改脚本）
#
# SL-9 / SL-10 说明：这两条管「锚点受众分层」——坐标是审查看的，讲解是读者看的。
# 与其它规则不同，它们**在代码围栏内也要查**（噪声主要就长在复刻代码块里），
# 因此实现上放在围栏跳过逻辑之前执行；符号锚点 os/x.rs:fn name 与块级区间题注
# （本节复刻 main.c:38-131）属合法形态，故意不在射程内。
#
# 实现约定与已知局限：
#   - fenced 代码块（``` / ~~~）内不检查（全量模式）；--diff 行级模式无围栏上下文，新增代码行
#     内出现类 token 可能误报——按报告人工确认
#   - 行内反引号包裹内容先剥离再匹配（`D-13` 作为代码标识符时合法）
#   - 词边界用 gawk 扩展 \< / \>（GNU Awk；POSIX awk 动态正则不支持 \b）

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"

# 增量门的 diff 范围读自唯一路径真源（2026-10-07 notes 迁移：旧写法把 pathspec 钉在
# notes 伞目录的 rewrite 分区上，在新布局下命中 0 个文件 → 门不报错但也不再拦任何新增行，即静默失效）
# shellcheck source=notes-layout.conf
source "$SCRIPT_DIR/notes-layout.conf"

STRICT=0
MODE="files"
RANGE="HEAD"
DIFFFILE=""
declare -A DIFF_LINES   # file -> "12 13 40"
TARGETS=()

# SL-12 禁用词表：两列（词、替代建议），加词不改脚本。缺表视为配置错误，不静默放行。
WORDS_FILE="prompt/review-rules/forbidden-words.tsv"
if [ ! -f "$WORDS_FILE" ]; then
  echo "⛔ 缺禁用词表：$WORDS_FILE（SL-12 无法执行）" >&2
  exit 2
fi

usage() { echo "Usage: $0 [--strict] FILE... | --diff [RANGE] | --diff-file FILE | --dir DIR | --self-test" >&2; exit 2; }

while [[ $# -gt 0 ]]; do
  case "$1" in
    --strict) STRICT=1; shift ;;
    --diff)
      MODE="diff"
      if [ $# -gt 1 ] && [[ "$2" != -* ]]; then
        RANGE="$2"; shift
        # R13-D3（同 R8-D5）：把文件路径当 revision 传进来会 fatal 却仍"通过"（假绿）。
        if [ -e "$RANGE" ]; then
          echo "⛔ --diff 的参数是 git revision（默认 HEAD），不是文件路径：$RANGE" >&2
          echo "   要查单篇文档的增量请先 git add，再跑 --diff（不带参数）；要全量检查请直接传文件名。" >&2
          exit 2
        fi
      fi
      shift ;;
    --dir) MODE="dir"; shift ;;
    --diff-file)
      MODE="diff-file"
      if [ $# -lt 2 ] || [[ "$2" == -* ]]; then usage; fi
      DIFFFILE="$2"; shift 2 ;;
    --self-test) MODE="self-test"; shift ;;
    -h|--help) usage ;;
    -*) echo "Unknown option: $1" >&2; usage ;;
    *) TARGETS+=("$1"); shift ;;
  esac
done

PROG="$(mktemp)"
trap 'rm -f "$PROG" "${PROG}.map" "${PROG}.body"' EXIT

cat > "$PROG" <<'AWK'
function strip_inline_code(line,   out, i, n, c, incode) {
  out = ""; incode = 0; n = length(line)
  for (i = 1; i <= n; i++) {
    c = substr(line, i, 1)
    if (c == "`") { incode = !incode; out = out " "; continue }
    out = out (incode ? " " : c)
  }
  return out
}
function match_one(clean, raw, pat, id, msg) {
  if (match(clean, pat)) {
    printf "%s:%d: [%s] %s :: %s\n", file, linenr, id, msg, substr(raw, RSTART, RLENGTH)
    hits[id]++
    if (id != "SL-5b" && id != "SL-8") err_hits++
  }
}
BEGIN {
  nfence = 0
  if (map != "") {
    n = split(map, pairs, " ")
    for (i = 1; i <= n; i++) {
      if (pairs[i] == "") continue          # map 前导空格产生的空段
      want[pairs[i] + 0] = 1
    }
  }
  # SL-12 词表：按字面 index() 匹配，避免把词里的正则元字符当语法。
  nw = 0
  if (wlfile != "") {
    while ((getline line < wlfile) > 0) {
      if (line == "" || line ~ /^#/) continue
      n = split(line, f, "\t")
      if (n < 1 || f[1] == "" || f[1] == "word") continue
      nw++
      words[nw] = f[1]
      repl[nw] = (n >= 2 && f[2] != "") ? f[2] : "见词表"
    }
    close(wlfile)
  }
}
{
  raw = $0
  if (diffmode == 1) {
    if (!(NR in want)) next
    linenr = NR
  } else {
    linenr = NR
  }
  # 坐标类规则在代码围栏内也要查（噪声主要长在复刻代码块里），故排在围栏跳过之前
  match_one(raw, raw, "/\\*[[:space:]]*[0-9]{1,4}([[:space:]]*[-—–:：/][[:space:]]*([a-zA-Z_.]{1,24}:[0-9]{1,4})?[0-9]*)*[[:space:]]*\\*/", "SL-9", "孤立坐标注释（数字属审查锚点，应移入锚点底账）")
  match_one(raw, raw, "/\\*[[:space:]]*[0-9]{1,4}[[:space:]]*[:：][[:space:]]*[^*]*\\*/", "SL-10", "坐标与讲解同框（讲解留下、数字移入底账）")
  match_one(raw, raw, "（L[0-9]+，工具生成）", "SL-10", "工具派生行号提示占正文（应移入底账）")
  # SL-11（Round 1 F 回归暴露）：工单号/过程标记入正文——含代码围栏内（工单号常藏在命令/注释里）。
  match_one(raw, raw, "\bfix[0-9]+\b|续-[0-9]+|首亮|（[^）]*(现场|取证|工单|bagging)[^）]*）", "SL-11", "工单号/过程标记入正文（fixNN/续-N/首亮/（…现场）等，属修复史叙事，应移入 .review）")
  if (diffmode != 1) {
    if (nfence == 0 && raw ~ /^[[:space:]]*(```|~~~)/) { nfence = 1; next }
    else if (nfence == 1) { if (raw ~ /^[[:space:]]*(```|~~~)/) nfence = 0; next }
  }
  # R9-D4 / R10-D1：头部日期豁免的**真实形态**有四种——`> **创建**:`、`> **重写**:`、
  # `> **生成日期**:`，以及 `> **状态**: 已改写（…）`（全仓 26 篇）。只豁免冒号紧随字段名的那种
  # 会漏掉最后一种（R10-D1 复现）。
  is_header_date = (raw ~ /^>[[:space:]]*\*\*(创建|重写|生成日期|状态)\*\*[[:space:]]*[:：]/)  # 2026-10-08 R5-D2：设计快照模板强制「生成日期」头行
  clean = strip_inline_code(raw)
  # awk 的 /regex/ 作实参会退化为布尔——必须用字符串动态正则（反斜杠双写）
  match_one(clean, raw, "\\<V[0-9]+-(P[0-9]+|A[0-9]+|T[0-9]+)(-[0-9]+)?\\>", "SL-1", "review 批次编号")
  match_one(clean, raw, "\\<FIX-[0-9]+\\>", "SL-2", "修复条目编号")
  match_one(clean, raw, "\\<P[0-9]+-[0-9]+\\>", "SL-3", "issue 编号")
  match_one(clean, raw, "\\bD-[0-9]+\\b", "SL-3", "issue 编号")
  match_one(clean, raw, "\\bR-[0-9]+\\b", "SL-3", "issue 编号")
  match_one(clean, raw, "\\bW-[0-9]+\\b", "SL-3", "issue 编号")
  if (!is_header_date) match_one(clean, raw, "20[0-9][0-9]-[0-9][0-9]-[0-9][0-9]", "SL-4", "正文日期（头部创建/重写行豁免）")
  match_one(clean, raw, "旧文档|旧版|已修复|修复前|原实现|旧实现|前版|原先", "SL-5", "修复史叙事")
  match_one(clean, raw, "本表不列|本文档不展开|不替.{0,6}抢|论证归属|写作策略|文档维护者", "SL-6", "写作策略元注释")
  match_one(clean, raw, "scan\\.md|STATE\\.md|VERIFY-CHECK|Pattern #[0-9]+|模式 [0-9]+|Gate [0-9A-Z]|反查维度", "SL-7", "review 工具术语")
  if (strict == 1) {
    match_one(clean, raw, "最初|曾经|后来", "SL-5b", "可能的设计历史（人工判断）")
    match_one(clean, raw, "\\<P[0-9]\\>", "SL-8", "裸优先级词")
  }
  # SL-12：直译/生造词。只查 prose（inline code 已剥离），词表外的新词由 editor brief 兜底。
  for (i = 1; i <= nw; i++) {
    if (index(clean, words[i]) > 0) {
      printf "%s:%d: [SL-12] 直译/生造词：%s（建议：%s）:: %s\n", file, linenr, words[i], repl[i], words[i]
      hits["SL-12"]++
      err_hits++
    }
  }
}
END {
  for (k in hits) printf "SUMMARY\t%s\t%d\n", k, hits[k]
  if (err_hits > 0) printf "SUMMARY\tERROR_TOTAL\t%d\n", err_hits
}
AWK

run_lint() { # FILE [MAP] — MAP 形如 "1:12 2:13"（第 n 行输入 : 原文件行号）
  local file="$1" map="${2:-}"
  if [ -n "$map" ]; then
    awk -f "$PROG" -v file="$file" -v strict="$STRICT" -v diffmode=1 -v map="$map" -v wlfile="$WORDS_FILE" "$file"
  else
    awk -f "$PROG" -v file="$file" -v strict="$STRICT" -v diffmode=0 -v wlfile="$WORDS_FILE" "$file"
  fi
}

# -------------------------------------------------- self-test
do_self_test() {
  local ft="tools/.doc-style-selftest"
  rm -rf "$ft"; mkdir -p "$ft"
  trap 'rm -rf "$ft"' EXIT

  cat > "$ft/bad.md" <<'EOF'
r2 回归 review 中实施了 4 项卓越性改进（V12-P1-2）。
**A-3 v2（2026-08-16，todo P1-1）**：v1 用纯 bump，FIX-20 改为 free-list。
（**注意：旧文档误标为 0**，原实现将 X 写成 Y，2026-08-15 review 已修复，见 D-13。）
**本表不列的存储决策**……本文档不展开评估上述方向的工程细节。
产物见 scan.md 与 STATE.md，按 Pattern #66 与 Gate H 处理。
EOF

  cat > "$ft/clean.md" <<'EOF'
> **创建**: 2026-08-15
> **重写**: 2026-09-01
保护模式下的地址翻译依赖 `CR3` 寄存器（见 os/kernel/src/clock.rs:fn clock_init）。
`[ARCH: New, 三架构统一抽象]` 标注按项目约定三处一致。
交叉引用见 §3.2 与 15-clock-timer.md。
EOF

  # 锚点受众分层夹具：三类噪声 + 两类合法形态（后者绝不可被误报）
  cat > "$ft/anchors.md" <<'EOF'
EXTERN struct rproc rproc[NR_PROCS];                                /* 34 */
get_mem_chunks(mem_chunks);    /* 455 — utility.c:44 */
  unsigned fp_flags;               /* 16: 进程标志 */
变量定义见 os/libs/minix-sef/src/lib.rs:fn sef_receive_status（L123，工具生成）。
EOF

  cat > "$ft/anchor-ok.md" <<'EOF'
本节复刻 `rs/main.c:38-131` 的 dispatch 循环（块级区间题注，读者需要）。
符号锚点 `os/kernel/src/clock.rs:fn clock_init` 不随代码漂移，属合法形态。
讲解留在原位：`unsigned fp_flags;  /* 进程标志 */`
EOF

  cat > "$ft/history.md" <<'EOF'
Minix3 最初把进程表放在 BSS 段，后来 FS 也复用同一张表。
EOF

  # SL-11 夹具：工单号藏在代码围栏注释里（围栏内也要查）
  cat > "$ft/ticket.md" <<'EOF'
```bash
# 判断 reclaim guard 是否恒不触发（fix27 现场）
rg -n "bootstrap_len" os/kernel/src/lib.rs
```
EOF

  # SL-12 夹具：直译/生造词
  cat > "$ft/forbidden.md" <<'EOF'
这条通路在旧稿里叫「腿」，另一条叫「接缝」。
EOF

  local out rc=0
  out="$("$0" "$ft/bad.md" "$ft/clean.md" "$ft/history.md" "$ft/anchors.md" "$ft/ticket.md" "$ft/forbidden.md" 2>&1)" && rc=0 || rc=$?
  if [ "$rc" -ne 1 ]; then
    echo "SELF-TEST FAIL: 含违规样例应 exit 1，实际 $rc" >&2
    echo "$out" >&2
    exit 1
  fi
  if echo "$out" | grep -q "clean.md:"; then
    echo "SELF-TEST FAIL: 干净样例被误报：" >&2
    echo "$out" | grep "clean.md:" >&2
    exit 1
  fi
  if echo "$out" | grep -q "history.md:.*SL-11"; then
    echo "SELF-TEST FAIL: 合法历史被 SL-11 误报" >&2; echo "$out" >&2; exit 1
  fi
  for id in SL-1 SL-2 SL-3 SL-4 SL-5 SL-6 SL-7 SL-9 SL-11 SL-12; do
    echo "$out" | grep -q "\[$id\]" || { echo "SELF-TEST FAIL: $id 未命中" >&2; echo "$out" >&2; exit 1; }
  done

  local sout
  sout="$("$0" --strict "$ft/history.md" 2>&1 || true)"
  if ! echo "$sout" | grep -q "SL-5b"; then
    echo "SELF-TEST FAIL: --strict 下 SL-5b 未命中" >&2
    echo "$sout" >&2
    exit 1
  fi

  echo "SELF-TEST PASS（组1 全类命中；组2 零误报；组3 合法历史默认零命中、--strict 命中 SL-5b）"
  trap - EXIT
  rm -rf "$ft"
}

if [ "$MODE" = "self-test" ]; then do_self_test; exit 0; fi

# -------------------------------------------------- 目标收集
if [ "$MODE" = "dir" ]; then
  [ ${#TARGETS[@]} -eq 1 ] || usage
  mapfile -t DIRFILES < <(find "${TARGETS[0]}" -name '*.md' -type f \
    | grep -v '/\.design/' | grep -v '/meta/design/' | grep -v '/meta/' | grep -v '/archive' | grep -v '/draft' | sort)
  TARGETS=("${DIRFILES[@]}")
elif [ "$MODE" = "diff" ]; then
  while IFS=$'\t' read -r file lines; do
    # 正式文档门只管 {tree}/{stage}/NN-*.md；meta/ 过程文档（台账、裁决、迁移）不扫。
    [[ "$file" == rewrite-notes/meta/* ]] && continue
    DIFF_LINES["$file"]="${DIFF_LINES[$file]:-} $lines"
  done < <( { git diff -U0 "$RANGE" -- "${NOTES_TREES[@]}"; git diff -U0 --cached -- "${NOTES_TREES[@]}"; } \
    | awk '
        /^\+\+\+ b\// { file = substr($2, 3); next }
        /^@@ -[0-9]+(,[0-9]+)? \+([0-9]+)(,([0-9]+))? @@/ {
          hunk = $3
          start = substr(hunk, 2) + 0
          split(hunk, hparts, ",")
          cnt = (hparts[2] == "" ? 1 : hparts[2] + 0)
          if (cnt > 0) { out = ""; for (i = 0; i < cnt; i++) out = out " " (start + i); print file "\t" out }
        }
      ' )
  # 空关联数组在 set -u 下 ${#arr[@]} / ${!arr[@]} 都可能 unbound（bash<4.4）——统一用 ${arr[@]+…} 探测
  TARGETS=()
  if [ -n "${DIFF_LINES[*]+x}" ]; then TARGETS=("${!DIFF_LINES[@]}"); fi
  total=0
  if [ -n "${DIFF_LINES[*]+x}" ]; then
    for f in "${!DIFF_LINES[@]}"; do
      for l in ${DIFF_LINES[$f]}; do total=$((total + 1)); done
    done
  fi
  echo "diff 范围：${#TARGETS[@]} 个文件 / $total 个新增行（RANGE=$RANGE，限 ${NOTES_TREES[*]}；规则文件不在增量门范围）" >&2
elif [ "$MODE" = "diff-file" ]; then
  [ -f "$DIFFFILE" ] || { echo "⛔ --diff-file 目标不存在：$DIFFFILE" >&2; exit 2; }
  case "$DIFFFILE" in
    rewrite-notes/meta/*) echo "meta/ 过程文档不在增量门范围：$DIFFFILE" >&2; exit 0 ;;
  esac
  if ! git ls-files --error-unmatch "$DIFFFILE" >/dev/null 2>&1; then
    # 新文件没有 HEAD 基线：全文都算新增，按全量跑。
    MODE="files"; TARGETS=("$DIFFFILE")
  else
    while IFS=$'\t' read -r file lines; do
      [[ "$file" == rewrite-notes/meta/* ]] && continue
      DIFF_LINES["$file"]="${DIFF_LINES[$file]:-} $lines"
    done < <( git diff -U0 HEAD -- "$DIFFFILE" \
      | awk '
          /^\+\+\+ b\// { file = substr($2, 3); next }
          /^@@ -[0-9]+(,[0-9]+)? \+([0-9]+)(,([0-9]+))? @@/ {
            hunk = $3
            start = substr(hunk, 2) + 0
            split(hunk, hparts, ",")
            cnt = (hparts[2] == "" ? 1 : hparts[2] + 0)
            if (cnt > 0) { out = ""; for (i = 0; i < cnt; i++) out = out " " (start + i); print file "\t" out }
          }
        ' )
    TARGETS=()
    if [ -n "${DIFF_LINES[*]+x}" ]; then TARGETS=("${!DIFF_LINES[@]}"); fi
    total=0
    if [ -n "${DIFF_LINES[*]+x}" ]; then
      for f in "${!DIFF_LINES[@]}"; do
        for l in ${DIFF_LINES[$f]}; do total=$((total + 1)); done
      done
    fi
    echo "diff-file 范围：${#TARGETS[@]} 个文件 / $total 个新增行（$DIFFFILE）" >&2
  fi
fi

if [ ${#TARGETS[@]} -eq 0 ]; then
  if [ "$MODE" = "diff-file" ]; then
    allow="tools/style-baseline/${DIFFFILE#./}.allow"
    if [ -f "$allow" ]; then
      echo "存量篇文风基线暂准：$allow（重写时删除）" >&2
      exit 0
    fi
    # 零新增行不能当作「干净」：已提交的违规仍要按全量查。
    echo "无新增/修改行；按全量检查 $DIFFFILE（出版口径）" >&2
    MODE="files"; TARGETS=("$DIFFFILE")
  elif [ "$MODE" = "diff" ]; then
    echo "无新增/修改的正式文档行，增量门通过（未检查存量；出版前需全量）" >&2
    exit 0
  else
    echo "无检查目标" >&2
    exit 2
  fi
fi

# -------------------------------------------------- 执行（单次遍历，收集输出与汇总）
ALL_OUT="$(mktemp)"
err_total=0
for f in "${TARGETS[@]}"; do
  [ -f "$f" ] || { echo "Not a file: $f" >&2; exit 2; }
  if { [ "$MODE" = "diff" ] || [ "$MODE" = "diff-file" ]; } && [ -n "${DIFF_LINES[$f]+x}" ]; then
    map="${DIFF_LINES[$f]}"
    run_lint "$f" "$map" >> "$ALL_OUT" || true
  else
    run_lint "$f" >> "$ALL_OUT" || true
  fi
done

grep -v "^SUMMARY" "$ALL_OUT" || true
awk '/^SUMMARY/ && $2 != "ERROR_TOTAL" { s[$2] += $3 }
     /^SUMMARY/ && $2 == "ERROR_TOTAL"  { e += $3 }
     END { for (k in s) printf "%s=%d ", k, s[k]; printf "| error级=%d\n", e+0 }' "$ALL_OUT" | sed 's/^/命中汇总：/'
awk '/^SUMMARY/ && $2 == "ERROR_TOTAL" { e += $3 } END { exit (e > 0) ? 1 : 0 }' "$ALL_OUT" || err_total=1

rm -f "$ALL_OUT"
[ "$err_total" = 0 ] && exit 0
exit 1
