#!/usr/bin/env bash
# generate-derived-skills.sh — Workflow v4 派生（P3 重写）
#
# 源：prompt/skill/<name>/SKILL.md
# 派生：.trae/skills/<name>/SKILL.md、.codex/skills/<name>/SKILL.md、.claude/skills/<name>/SKILL.md
# 入口：.agents/skills/<name> → ../../prompt/skill/<name>
#
# 用法：
#   tools/generate-derived-skills.sh            # 生成（默认三端）
#   tools/generate-derived-skills.sh --check    # 只检查漂移
#   tools/generate-derived-skills.sh --self-test
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

sync_root() { # <root> <check 0|1>
  local root="$1" check="$2" drift=0 src name target dst
  for src in "$root"/prompt/skill/*/SKILL.md; do
    [[ -f "$src" ]] || continue
    name="$(basename "$(dirname "$src")")"
    for target in trae codex claude; do
      dst="$root/.$target/skills/$name/SKILL.md"
      if [[ "$check" == "1" ]]; then
        if [[ ! -f "$dst" ]] || ! cmp -s "$src" "$dst"; then
          echo "  DRIFT $target/$name" >&2
          drift=$((drift + 1))
        fi
      else
        mkdir -p "$(dirname "$dst")"
        cp "$src" "$dst"
        echo "  GEN   $target/$name"
      fi
    done
    if [[ "$check" == "1" ]]; then
      [[ -f "$root/.agents/skills/$name/SKILL.md" ]] || { echo "  MISS .agents/$name" >&2; drift=$((drift + 1)); }
    else
      mkdir -p "$root/.agents/skills"
      ln -sfn "../../prompt/skill/$name" "$root/.agents/skills/$name"
      echo "  LINK  .agents/$name"
    fi
  done
  if [[ "$check" == "1" ]]; then
    (( drift == 0 )) && { echo "✅ No drift detected."; return 0; }
    echo "❌ $drift drift/missing" >&2
    return 1
  fi
  echo "✅ Generated. Run tools/check-review-rules.sh to validate."
  return 0
}

if [[ "${1:-}" == "--self-test" ]]; then
  T=$(mktemp -d); trap "rm -rf '$T'" EXIT
  mkdir -p "$T/prompt/skill/foo"
  printf -- '---\nname: foo\ndescription: x\n---\n' > "$T/prompt/skill/foo/SKILL.md"
  sync_root "$T" 0 >/dev/null
  sync_root "$T" 1 >/dev/null || { echo "SELF-TEST FAIL: 刚生成却报漂移" >&2; exit 1; }
  printf 'drift\n' >> "$T/.codex/skills/foo/SKILL.md"
  if sync_root "$T" 1 >/dev/null 2>&1; then echo "SELF-TEST FAIL: 漂移未拦截" >&2; exit 1; fi
  echo "SELF-TEST PASS generate-derived-skills"
  exit 0
fi

CHECK=0
if [[ "${1:-}" == "--check" ]]; then CHECK=1; fi
sync_root "$ROOT" "$CHECK"
