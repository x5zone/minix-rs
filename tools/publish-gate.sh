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

append_event() { # <doc_id> <doc_sha> <status> <type> [notes]
  local doc_id="$1" doc_sha="$2" status="$3" typ="$4" notes="${5:-}"
  local row
  row=$(python3 - "$doc_id" "$doc_sha" "$NOTE" "$NOTE_SHA" "$AUTHOR" "$status" "$typ" "$notes" <<'PY'
import json, sys
from datetime import datetime, timezone
doc_id, doc_sha, note, note_sha, author, status, typ, notes = sys.argv[1:9]
ts = datetime.now(timezone.utc).isoformat(timespec="seconds")
print(json.dumps({
    "review_id": f"PUBLISH-{doc_id}-{typ}-{ts}".replace("/", "_"),
    "doc_id": doc_id, "edition": "workflow-v4", "round": "",
    "review_type": "publication-gate", "unit_ids": "",
    "reviewer": f"author:{author}", "target_commit": "",
    "doc_sha": doc_sha, "report_path": note, "report_sha": note_sha,
    "status": status, "seq": "post-14", "unit_sha": typ, "notes": notes,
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
  # 评审 P1-19：publish-gate 不能只看 author-read 事件；写 publication 前重跑
  # author-read-eligibility（同一 severity 过滤：P0/P1/P2 阻断，P3 记录）。
  doc_id="$(python3 - "$d" <<'PY'
import sys, pathlib
p = pathlib.Path(sys.argv[1]).resolve()
stage = p.parent.name
print(f"{stage}/{p.stem}" if stage not in ("", ".", "rewrite-notes") else p.stem)
PY
)"
  if ! python3 tools/workflow-run.py --db "$DB" author-read-eligibility \
        --doc "$doc_id" --readonly; then
    echo "⛔ $doc_id: 未通过 author-read-eligibility（P0/P1/P2 或步骤/预审未清）"
    rc=1
    continue
  fi
  if [ "$REQUIRE_ME" -eq 1 ]; then
    if ! python3 - "$d" "$DB" <<'PY'
import sys, pathlib, hashlib, importlib.util, csv
doc, db = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
p = doc.resolve()
stage = p.parent.name
doc_id = f"{stage}/{p.stem}" if stage not in ("", ".", "rewrite-notes") else p.stem
# v2 四家一致 P1：纯子串判据（任意历史 PROCEED 即过）是出版门最松的一环。
# 复用 workflow-run 的 sticky 口径：me verdict 绑定当前 doc sha、无 sticky
# BLOCK/ESCALATE、且该 fresh PROCEED 回验 verified receipt。
spec = importlib.util.spec_from_file_location("_wr_pg", pathlib.Path("tools/workflow-run.py"))
wr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wr)
doc_sha = hashlib.sha256(p.read_bytes()).hexdigest()
verdicts = wr._me_verdicts(db, doc_id, "14", doc_sha)
if not verdicts:
    print(f"⛔ {doc_id}: 缺绑定当前 doc_sha 的 step14 me 预审（X 口径：verdict 须绑定产物）", file=sys.stderr); sys.exit(1)
sticky = next((v for v in reversed(verdicts) if v in ("BLOCK", "ESCALATE")), "")
if sticky:
    print(f"⛔ {doc_id}: step14 me verdict={sticky}（sticky，未解除）", file=sys.stderr); sys.exit(1)
events = list(csv.DictReader((db / "review_event.csv").open(newline="", encoding="utf-8")))
me_fresh = [e for e in events if e["doc_id"] == doc_id and e["review_type"] == "dispatch-result"
            and e["reviewer"] == "me-agent" and e.get("doc_sha") == doc_sha
            and e.get("status") == "completed-pass" and "verdict=PROCEED" in (e.get("notes") or "")
            and wr._fresh_report_event(e, doc_sha)]
ok_verified = any(wr._receipt_event_verified(e, db)[0] for e in me_fresh)
if not ok_verified:
    print(f"⛔ {doc_id}: step14 me PROCEED 未经 verified receipt 回验", file=sys.stderr); sys.exit(1)
# X 口径（裁决 ⑧⑨）：出版门槛 = 证据链（verified receipts + open=0 + 机械门），
# 作者亲签不再是出版门——作者阅读/追认可选（checkpoint 想看就看，veto 随时有牙）。
print(f"me-pass OK {doc_id}: step14 me PROCEED（绑定当前 doc_sha，verified 回验通过）")
PY
    then
      # P0-3：me 门失败必须终止该文档的出版流程，不能继续落到 PASS 分支。
      rc=1
      continue
    fi
  fi
  # P1-10：publication 事件记录当时的 finding 快照，晚到 P2/P3 或状态变化可机械对账。
  snapshot="$(python3 - "$DB" "$doc_id" <<'PY'
import csv, hashlib, pathlib, sys
db = pathlib.Path(sys.argv[1]); doc = sys.argv[2]
p = db / "finding.csv"
rows = list(csv.DictReader(p.open(newline="", encoding="utf-8"))) if p.is_file() else []
parts = []
for r in rows:
    if r.get("doc_id") == doc and r.get("severity") in ("P0", "P1", "P2", "P3"):
        parts.append("|".join(str(r.get(k, "") or "") for k in
                               ("finding_id", "severity", "status", "backlog_id")))
print(hashlib.sha256("\n".join(sorted(parts)).encode("utf-8")).hexdigest())
PY
)"
  # P1-5：晚到/变更的 finding 使既有 publication PASS 失效；snapshot 不同即拒绝。
  prev_snap="$(python3 - "$DB" "$doc_id" <<'PY'
import csv, pathlib, re, sys
db = pathlib.Path(sys.argv[1]); doc = sys.argv[2]
p = db / "review_event.csv"
last = ""
if p.is_file():
    for r in csv.DictReader(p.open(newline="", encoding="utf-8")):
        if (r.get("review_type") == "publication-gate"
                and r.get("doc_id") == doc
                and r.get("status") == "PASS"):
            m = re.search(r"finding_snapshot_sha=([0-9a-f]{64})", r.get("notes") or "")
            if m:
                last = m.group(1)
print(last)
PY
)"
  if [ -n "$prev_snap" ] && [ "$prev_snap" != "$snapshot" ]; then
    echo "⛔ $doc_id: finding 集合在既有 publication PASS 之后发生变化（snapshot 不符）；须重新 author-read 后再出版"
    rc=1
    continue
  fi
  if python3 tools/doc-publication-check.py "$d" --gate --db "$DB"; then
    append_event "$d" "$doc_sha" "PASS" "doc" \
      "finding_snapshot_sha=$snapshot" || rc=1
  else
    append_event "$d" "$doc_sha" "FAIL" "doc" \
      "finding_snapshot_sha=$snapshot" || rc=1
    rc=1
  fi
done
exit "$rc"
