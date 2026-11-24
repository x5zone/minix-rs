#!/usr/bin/env bash
# publication-gate-changed.sh — 对本次改动的正式篇目跑零基线出版门（T5）
# 用法：tools/publication-gate-changed.sh [base]   # 默认 HEAD^
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
base="${1:-HEAD^}"
if ! git rev-parse --verify "$base" >/dev/null 2>&1; then
  echo "publication-gate: base 不存在：$base" >&2
  exit 2
fi
mapfile -t docs < <(
  { git diff --name-only "$base"...HEAD -- 'rewrite-notes/*-stage-*/*.md'; \
    git diff --name-only "$base" -- 'rewrite-notes/*-stage-*/*.md'; } \
    | sort -u \
    | grep -E '^rewrite-notes/[^/]+-stage-[^/]+/[0-9]{2}-[^/]+\.md$' \
    | grep -Ev '/([0-9]{2})-(design|review|forensics|adjudication|evidence|request|backlog|history|learn)' \
    || true
)
if [ "${#docs[@]}" -eq 0 ]; then
  echo "publication-gate: no changed formal docs"
  exit 0
fi
rc=0
for d in "${docs[@]}"; do
  echo "=== $d"
  if ! python3 tools/doc-publication-check.py "$d" --gate; then rc=1; fi
done
exit "$rc"
