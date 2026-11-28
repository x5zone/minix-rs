#!/usr/bin/env bash
# publish-gate.sh — 显式出版时点门 + 放行事件
#
# 为什么不在每次 push 跑：v4 重构期作者尚未读任何 v4 文档，强制全量出版门会让存量全红。
# 出版是显式时点；本脚本要求每个文档有同 doc_sha 的 author-read PASS，并写
# review_event（signer/doc_sha/rc/note_sha），供事后对账。
#
# 用法：
#   tools/publish-gate.sh --note <读者记录> [--require-me-pass] <formal-doc> [...]
#   tools/publish-gate.sh --note <读者记录> --code <rs-file> [...]
# --require-me-pass：额外要求 me-agent 对最终 unit 的 PREJUDGE=PROCEED 且作者已按 unit 追认。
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

REQUIRE_ME=0

usage() {
  echo "Usage: tools/publish-gate.sh --note <file> [--author-sign NAME] [--db DIR]" >&2
  echo "       [--require-me-pass] [--code <rs-file> ...] <formal-doc> ..." >&2
  exit 2
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --note) NOTE="$2"; shift 2 ;;
    --author-sign) AUTHOR="$2"; shift 2 ;;
    --db) DB="$2"; shift 2 ;;
    --require-me-pass) REQUIRE_ME=1; shift ;;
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

# C2：历史逃逸事件的报警消费者。skip-audit 有任一非零告警即拒绝出版。
# 这是把「账本记了 176 次跳过却无人读」变成会阻断的门的那一步。
echo "=== skip-audit（历史逃逸事件）"
if ! python3 tools/skip-audit.py --db "$DB"; then
  echo "⛔ skip-audit 告警未清零：拒绝出版（明细见上）" >&2
  exit 1
fi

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
  if [ "$REQUIRE_ME" -eq 1 ]; then
    if ! python3 - "$d" "$DB" <<'PY'
import csv, sys, pathlib
doc, db = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
p = doc.resolve()
stage = p.parent.name
doc_id = f"{stage}/{p.stem}" if stage not in ("", ".", "rewrite-notes") else p.stem
events = list(csv.DictReader((db / "review_event.csv").open(newline="", encoding="utf-8")))
me = [e for e in events if e["doc_id"] == doc_id and e["review_type"] == "dispatch-result"
      and e["reviewer"] == "me-agent" and "verdict=PROCEED" in (e.get("notes") or "")]
rat = [e for e in events if e["doc_id"] == doc_id and e["review_type"] == "unit-ratify"
       and e["status"] == "completed-pass"
       and e.get("reviewer") == "ratified-by-author"]
final = [s for e in rat for s in (e.get("notes") or "").split(";")[0]
         .replace("steps=", "").split(",") if s.strip() == "14"]
if not me:
    print(f"⛔ {doc_id}: 缺 me-agent PREJUDGE=PROCEED（最终 unit）", file=sys.stderr); sys.exit(1)
if not final:
    print(f"⛔ {doc_id}: 缺作者对 unit full/step14 的 ratify（provisional 未追认）", file=sys.stderr); sys.exit(1)
print(f"me-pass OK {doc_id}: PREJUDGE=PROCEED 且 unit 已追认")
PY
    then rc=1; fi
  fi
  if python3 tools/doc-publication-check.py "$d" --gate --db "$DB"; then
    append_event "$d" "$doc_sha" "PASS" "doc" || rc=1
  else
    append_event "$d" "$doc_sha" "FAIL" "doc" || rc=1
    rc=1
  fi
done
exit "$rc"
