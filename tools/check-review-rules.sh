#!/usr/bin/env bash
# check-review-rules.sh — Workflow v4 规范源与三端派生一致性（P3 重写）
#
# 检查：
#   1. prompt/VERSION 与 L0 体量（rule-inject --check）
#   2. L1 任务包、L2 triggers、14 份 checklist、briefs 齐备
#   3. 每个 prompt/skill/<name>/SKILL.md 在 .trae/.codex/.claude 有派生副本，
#      .agents/skills/<name> 符号链接可解析；frontmatter name 与目录一致
#   4. AGENTS.md 路由器指向 L0/briefs/skill
#   5. prompt/ 内（除 _archive-v3 与 WORKFLOW-REFACTOR-*.md）无旧规则路径活引用
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
errors=0
fail() { printf 'FAIL: %s\n' "$1" >&2; errors=$((errors + 1)); }
ok()   { printf '  OK: %s\n' "$1"; }

check_root() { # <root> <skip_tools 0|1>
  local root="$1" skip="${2:-0}"
  [[ -f "$root/prompt/VERSION" ]] || fail "缺 prompt/VERSION"
  if [[ -f "$root/prompt/VERSION" ]]; then
    [[ "$(tr -d '[:space:]' < "$root/prompt/VERSION")" == "4.1" ]] \
      || fail "prompt/VERSION 不是 4.0"
  fi
  if [[ "$skip" != "1" ]]; then
    python3 "$root/tools/rule-inject.py" --check >/dev/null 2>&1 \
      || fail "rule-inject --check 未过（L0 体量/缺文件）"
  fi
  local wl="$root/prompt/review-rules/forbidden-words.tsv"
  [[ -f "$wl" ]] || fail "缺 prompt/review-rules/forbidden-words.tsv"
  if [[ -f "$wl" ]]; then
    [[ "$(head -1 "$wl" | cut -f1)" == "word" ]] || fail "forbidden-words.tsv 表头不是 word"
    local rows; rows=$(($(wc -l < "$wl") - 1))
    (( rows >= 4 )) || fail "forbidden-words.tsv 少于 4 个词条"
    awk -F'\t' 'NF<2{exit 1}' "$wl" || fail "forbidden-words.tsv 有行不是两列"
  fi
  [[ -f "$root/prompt/review-rules/L0.md" ]] || fail "缺 L0：prompt/review-rules/L0.md"
  for f in doc-review code-review test-audit outline-review style process outline-template code-excellence; do
    [[ -f "$root/prompt/review-rules/$f.md" ]] || fail "缺 L1/模板：$f.md"
  done
  for f in p0-patterns chapter-contract publication unsafe fix; do
    [[ -f "$root/prompt/review-rules/triggers/$f.md" ]] || fail "缺 L2 trigger：$f.md"
  done
  for i in $(seq 1 14); do
    [[ -f "$root/prompt/review-rules/checklists/step-$(printf '%02d' "$i").md" ]] \
      || fail "缺 checklist step-$(printf '%02d' "$i").md"
  done
  for f in beginner-me g18 editor navigator reference instructional reader-b \
           instructional-outline editor-outline design-review seam-review; do
    [[ -f "$root/prompt/briefs/$f.md" ]] || fail "缺 brief：$f.md"
  done
  if [[ "$skip" != "1" ]]; then
    python3 "$root/tools/chapter-brief-check.py" "$root/prompt/briefs" >/dev/null 2>&1 \
      || fail "chapter-brief-check prompt/briefs 未过"
  fi
  local src name
  for src in "$root"/prompt/skill/*/SKILL.md; do
    [[ -f "$src" ]] || continue
    name="$(basename "$(dirname "$src")")"
    local declared
    declared="$(sed -n 's/^name:[[:space:]]*//p' "$src" | head -1 | tr -d '"'"'")"
    [[ "$declared" == "$name" ]] || fail "$src frontmatter name=$declared != $name"
    grep -q '^description:' "$src" || fail "$src 缺 description"
    for target in trae codex claude; do
      local dst="$root/.$target/skills/$name/SKILL.md"
      [[ -f "$dst" ]] || fail "缺派生：$dst（跑 tools/generate-derived-skills.sh）"
      if [[ -f "$dst" ]] && ! cmp -s "$src" "$dst"; then
        fail "派生漂移：$dst"
      fi
    done
    [[ -f "$root/.agents/skills/$name/SKILL.md" ]] || fail "缺 .agents 链接：$name"
  done
  [[ -f "$root/AGENTS.md" ]] || fail "缺 AGENTS.md"
  if [[ -f "$root/AGENTS.md" ]]; then
    grep -q 'prompt/review-rules/L0.md' "$root/AGENTS.md" || fail "AGENTS.md 未指向 L0"
    grep -q 'prompt/briefs/' "$root/AGENTS.md" || fail "AGENTS.md 未指向 briefs"
    grep -q 'prompt/skill/' "$root/AGENTS.md" || fail "AGENTS.md 未指向 skill"
  fi
  local hits
  hits=$(grep -RIn 'prompt/review-rules/review\.md' "$root/prompt" \
           --exclude-dir=_archive-v3 --exclude='WORKFLOW-REFACTOR-*.md' 2>/dev/null || true)
  [[ -z "$hits" ]] || { printf '%s\n' "$hits" | head -5 >&2; fail "prompt/ 内仍有旧规则活引用"; }
  (( errors == 0 )) && ok "规范源 / 三端派生 / 路由器一致"
  return 0
}

self_test() {
  local t; t=$(mktemp -d); trap "rm -rf '$t'" EXIT
  mkdir -p "$t/prompt/review-rules/triggers" "$t/prompt/review-rules/checklists" \
           "$t/prompt/briefs" "$t/prompt/skill/foo" "$t/tools" \
           "$t/.trae/skills/foo" "$t/.codex/skills/foo" "$t/.claude/skills/foo" "$t/.agents/skills"
  echo 4.1 > "$t/prompt/VERSION"
  printf '# L0\n' > "$t/prompt/review-rules/L0.md"
  for f in doc-review code-review test-audit outline-review style process outline-template code-excellence; do
    printf '# %s\n' "$f" > "$t/prompt/review-rules/$f.md"
  done
  for f in p0-patterns chapter-contract publication unsafe fix; do
    printf '# %s\n' "$f" > "$t/prompt/review-rules/triggers/$f.md"
  done
  for i in $(seq 1 14); do printf '# step\n' > "$t/prompt/review-rules/checklists/step-$(printf '%02d' "$i").md"; done
  printf 'word\treplacement\n腿\t通路\n接缝\t衔接\n射程\t适用范围\n关在低地址\t限制在低地址\n' > "$t/prompt/review-rules/forbidden-words.tsv"
  for f in beginner-me g18 editor navigator reference instructional reader-b instructional-outline editor-outline design-review seam-review; do
    printf '# %s\n' "$f" > "$t/prompt/briefs/$f.md"
  done
  printf -- '---\nname: foo\ndescription: x\n---\n' > "$t/prompt/skill/foo/SKILL.md"
  cp "$t/prompt/skill/foo/SKILL.md" "$t/.trae/skills/foo/SKILL.md"
  cp "$t/prompt/skill/foo/SKILL.md" "$t/.codex/skills/foo/SKILL.md"
  cp "$t/prompt/skill/foo/SKILL.md" "$t/.claude/skills/foo/SKILL.md"
  ln -s ../../prompt/skill/foo "$t/.agents/skills/foo"
  printf 'prompt/review-rules/L0.md prompt/briefs/ prompt/skill/\n' > "$t/AGENTS.md"
  errors=0; check_root "$t" 1 >/dev/null 2>&1
  (( errors == 0 )) || { echo "SELF-TEST FAIL: 合规树被判红" >&2; return 1; }
  rm -f "$t/.trae/skills/foo/SKILL.md"
  errors=0; check_root "$t" 1 >/dev/null 2>&1
  (( errors > 0 )) || { echo "SELF-TEST FAIL: 派生缺失未拦截" >&2; return 1; }
  cp "$t/prompt/skill/foo/SKILL.md" "$t/.trae/skills/foo/SKILL.md"
  rm -f "$t/prompt/review-rules/L0.md"
  errors=0; check_root "$t" 1 >/dev/null 2>&1
  (( errors > 0 )) || { echo "SELF-TEST FAIL: 缺 L0 未拦截" >&2; return 1; }
  echo "SELF-TEST PASS check-review-rules"
  return 0
}

if [[ "${1:-}" == "--self-test" ]]; then self_test; exit $?; fi
check_root "$ROOT" 0
if (( errors > 0 )); then
  printf '%d check-review-rules failure(s)\n' "$errors" >&2
  exit 1
fi
