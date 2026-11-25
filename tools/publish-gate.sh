#!/usr/bin/env bash
# publish-gate.sh — 显式出版时点门 + 放行事件
#
# 为什么不在每次 push 跑：v4 重构期作者尚未读任何 v4 文档，强制全量出版门会让存量全红。
# 出版是显式时点；本脚本要求每个文档有同 doc_sha 的 author-read PASS，并写
# review_event（signer/doc_sha/rc/note_sha），供事后对账。
#
# 用法：
#   tools/publish-gate.sh --note <读者记录> <formal-doc> [...]
#   tools/publish-gate.sh --note <读者记录> --code <rs-file> [...]
# 路径约定：--note 相对调用方 cwd；文档与 .rs 路径相对仓库根。
set -uo pipefail
CALLER_PWD="$PWD"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

DB="rewrite-notes/meta/db"
NOTE=""
AUTHOR="$(git config user.name 2>/dev/null || true)"
DOCS=()
CODE=()

usage() {
  echo "Usage: tools/publish-gate.sh --note <file> [--author-sign NAME] [--db DIR]" >&2
  echo "       [--code <rs-file> ...] <formal-doc> ..." >&2
  exit 2
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --note) NOTE="$2"; shift 2 ;;
    --author-sign) AUTHOR="$2"; shift 2 ;;
    --db) DB="$2"; shift 2 ;;
    --code) shift; while [ "$#" -gt 0 ] && [[ "$1" == *.rs ]]; do CODE+=("$1"); shift; done ;;
    -h|--help) usage ;;
    -*) echo "Unknown option: $1" >&2; usage ;;
    *) DOCS+=("$1"); shift ;;
  esac
done

if [ "${#DOCS[@]}" -eq 0 ] && [ "${#CODE[@]}" -eq 0 ]; then usage; fi
if [ "${#DOCS[@]}" -eq 0 ]; then echo "⛔ 至少给一篇正式文档（.md）；--code 只接 .rs" >&2; exit 2; fi
if [ -z "$NOTE" ]; then
  echo "⛔ 出版需要非空 --note（作者阅读记录）" >&2
  exit 2
fi
case "$NOTE" in /*) ;; *) NOTE="$CALLER_PWD/$NOTE" ;; esac
if [ ! -f "$NOTE" ] || [ ! -s "$NOTE" ]; then
  echo "⛔ 出版 --note 必须是非空的读者记录文件：$NOTE" >&2
  exit 2
fi
if [ -z "$AUTHOR" ]; then
  echo "⛔ 出版需要 --author-sign（或 git config user.name）" >&2
  exit 2
fi
GIT_AUTHOR="$(git config user.name 2>/dev/null || true)"
GIT_EMAIL="$(git config user.email 2>/dev/null || true)"
if [ -z "$GIT_AUTHOR" ] && [ -z "$GIT_EMAIL" ]; then
  echo "⛔ 无法读取 git 作者身份，不能确认出版署名" >&2
  exit 2
fi
if [ "$AUTHOR" != "$GIT_AUTHOR" ] \
   && { [ -z "$GIT_EMAIL" ] || { [ "$AUTHOR" != "$GIT_EMAIL" ] \
        && [ "$AUTHOR" != "${GIT_EMAIL%%@*}" ]; }; }; then
  echo "⛔ --author-sign 必须匹配 git 作者：$AUTHOR" >&2
  exit 2
fi
if [ ! -f "$DB/review_event.csv" ]; then
  python3 tools/workflow-ledger.py --db "$DB" init >/dev/null
fi
NOTE_SHA="$(sha256sum "$NOTE" | awk '{print $1}')"
rc=0

append_event() { # <doc_id> <doc_sha> <status> <type>
  local doc_id="$1" doc_sha="$2" status="$3" typ="$4"
  local row
  row=$(python3 - "$doc_id" "$doc_sha" "$NOTE" "$NOTE_SHA" "$AUTHOR" "$status" "$typ" <<'PY'
import json, sys
from datetime import datetime, timezone
doc_id, doc_sha, note, note_sha, author, status, typ = sys.argv[1:8]
ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
print(json.dumps({
    "review_id": f"PUBLISH-{doc_id}-{typ}-{ts}".replace("/", "_"),
    "doc_id": doc_id, "edition": "workflow-v4", "round": "",
    "review_type": "publication-gate", "unit_ids": "",
    "reviewer": f"author:{author}", "target_commit": "",
    "doc_sha": doc_sha, "report_path": note, "report_sha": note_sha,
    "status": status, "seq": "post-14", "unit_sha": typ,
}, ensure_ascii=False))
PY
)
  if ! python3 tools/workflow-ledger.py --db "$DB" append --table review_event --row "$row" >/dev/null; then
    echo "⛔ 出版审计事件写入失败：拒绝放行（$doc_id）" >&2
    return 1
  fi
  return 0
}

if [ "${#CODE[@]}" -gt 0 ]; then
  echo "=== publish code: ${CODE[*]}"
  if python3 tools/code-publication-check.py --gate "${CODE[@]}"; then
    append_event "code:${CODE[0]}" "" "PASS" "code" || rc=1
  else
    append_event "code:${CODE[0]}" "" "FAIL" "code" || rc=1
    rc=1
  fi
fi

for d in "${DOCS[@]}"; do
  echo "=== publish doc: $d"
  doc_sha="$(sha256sum "$d" | awk '{print $1}')"
  if python3 tools/doc-publication-check.py "$d" --gate --db "$DB"; then
    append_event "$d" "$doc_sha" "PASS" "doc" || rc=1
  else
    append_event "$d" "$doc_sha" "FAIL" "doc" || rc=1
    rc=1
  fi
done
exit "$rc"
