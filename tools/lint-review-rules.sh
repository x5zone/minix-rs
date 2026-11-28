#!/usr/bin/env bash
# lint-review-rules.sh — Workflow v4 规则树形状检查（P3 重写）
#
# 检查：
#   - prompt/VERSION = 4.1
#   - L0 五条 + ≤600 token（rule-inject --check）
#   - L1/L2/checklists/outline 模板齐备，规则文件有标题
#   - forbidden-words.tsv 两列、≥4 条
#   - briefs 通过 chapter-brief-check
#   - skill frontmatter name=目录名、description 非空
#   - AGENTS.md ≤8000 字符且指向 L0
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
errors=0
fail() { printf 'FAIL: %s\n' "$1" >&2; errors=$((errors + 1)); }
ok()   { printf '  OK: %s\n' "$1"; }

check_root() { # <root> <skip_tools 0|1>
  local root="$1" skip="${2:-0}"
  [[ -f "$root/prompt/VERSION" ]] || fail "缺 prompt/VERSION"
  [[ "$(tr -d '[:space:]' < "$root/prompt/VERSION" 2>/dev/null)" == "4.1" ]] \
    || fail "prompt/VERSION 不是 4.1"
  if [[ "$skip" != "1" ]]; then
    python3 "$root/tools/rule-inject.py" --check >/dev/null 2>&1 \
      || fail "rule-inject --check 未过（L0 体量/缺文件）"
  fi
  local f
  for f in "$root"/prompt/review-rules/*.md; do
    [[ -f "$f" ]] || continue
    head -1 "$f" | grep -q '^# ' || fail "$f 首行不是一级标题"
  done
  local n
  n=$(grep -c '^[0-9]\+\.' "$root/prompt/review-rules/L0.md" 2>/dev/null || true)
  [[ "$n" == "5" ]] || fail "L0 不是五条（实测 $n）"
  local wl="$root/prompt/review-rules/forbidden-words.tsv"
  [[ -f "$wl" ]] || fail "缺 forbidden-words.tsv"
  if [[ -f "$wl" ]]; then
    [[ "$(head -1 "$wl" | cut -f1)" == "word" ]] || fail "forbidden-words.tsv 表头不是 word"
    local rows; rows=$(($(wc -l < "$wl") - 1))
    (( rows >= 4 )) || fail "forbidden-words.tsv 少于 4 条"
    awk -F'\t' 'NF<2{exit 1}' "$wl" || fail "forbidden-words.tsv 有行不是两列"
  fi
  for i in $(seq 1 14); do
    [[ -f "$root/prompt/review-rules/checklists/step-$(printf '%02d' "$i").md" ]] \
      || fail "缺 checklist step-$(printf '%02d' "$i").md"
  done
  if [[ "$skip" != "1" ]]; then
    python3 "$root/tools/chapter-brief-check.py" "$root/prompt/briefs" >/dev/null 2>&1 \
      || fail "chapter-brief-check prompt/briefs 未过"
  fi
  local src name declared
  for src in "$root"/prompt/skill/*/SKILL.md; do
    [[ -f "$src" ]] || continue
    name="$(basename "$(dirname "$src")")"
    declared="$(sed -n 's/^name:[[:space:]]*//p' "$src" | head -1 | tr -d '"'"'")"
    [[ "$declared" == "$name" ]] || fail "$src name=$declared != $name"
    grep -q '^description:' "$src" || fail "$src 缺 description"
  done
  local ag="$root/AGENTS.md"
  [[ -f "$ag" ]] || fail "缺 AGENTS.md"
  if [[ -f "$ag" ]]; then
    local chars; chars=$(python3 -c 'import sys; print(len(open(sys.argv[1],encoding="utf-8").read()))' "$ag")
    (( chars <= 8000 )) || fail "AGENTS.md 体量 $chars > 8000 字符"
    grep -q 'prompt/review-rules/L0.md' "$ag" || fail "AGENTS.md 未指向 L0"
  fi
  (( errors == 0 )) && ok "规则树形状通过"
  return 0
}

self_test() {
  local t; t=$(mktemp -d); trap "rm -rf '$t'" EXIT
  mkdir -p "$t/prompt/review-rules/triggers" "$t/prompt/review-rules/checklists" \
           "$t/prompt/briefs" "$t/prompt/skill/foo" "$t/tools"
  echo 4.1 > "$t/prompt/VERSION"
  { echo '# L0'; for i in 1 2 3 4 5; do echo "$i. 条款"; done; } > "$t/prompt/review-rules/L0.md"
  for f in doc-review code-review test-audit outline-review style process outline-template code-excellence; do
    printf '# %s\n' "$f" > "$t/prompt/review-rules/$f.md"
  done
  for f in p0-patterns chapter-contract publication unsafe fix; do
    printf '# %s\n' "$f" > "$t/prompt/review-rules/triggers/$f.md"
  done
  for i in $(seq 1 14); do printf '# step\n' > "$t/prompt/review-rules/checklists/step-$(printf '%02d' "$i").md"; done
  printf 'word\treplacement\n腿\t通路\n接缝\t衔接\n射程\t适用范围\n关在低地址\t限制在低地址\n' > "$t/prompt/review-rules/forbidden-words.tsv"
  printf -- '---\nname: foo\ndescription: x\n---\n' > "$t/prompt/skill/foo/SKILL.md"
  printf 'prompt/review-rules/L0.md\n' > "$t/AGENTS.md"
  errors=0; check_root "$t" 1 >/dev/null 2>&1
  (( errors == 0 )) || { echo "SELF-TEST FAIL: 合规树被判红" >&2; return 1; }
  rm -f "$t/prompt/review-rules/checklists/step-14.md"
  errors=0; check_root "$t" 1 >/dev/null 2>&1
  (( errors > 0 )) || { echo "SELF-TEST FAIL: 缺 checklist 未拦截" >&2; return 1; }
  printf '# step\n' > "$t/prompt/review-rules/checklists/step-14.md"
  mkdir -p "$t/prompt/skill/bad"
  printf -- '---\nname: other\ndescription: x\n---\n' > "$t/prompt/skill/bad/SKILL.md"
  errors=0; check_root "$t" 1 >/dev/null 2>&1
  (( errors > 0 )) || { echo "SELF-TEST FAIL: name≠目录未拦截" >&2; return 1; }
  echo "SELF-TEST PASS lint-review-rules"
  return 0
}

if [[ "${1:-}" == "--self-test" ]]; then self_test; exit $?; fi
check_root "$ROOT" 0
if (( errors > 0 )); then
  printf '%d lint-review-rules failure(s)\n' "$errors" >&2
  exit 1
fi
