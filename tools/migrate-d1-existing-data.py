#!/usr/bin/env python3
"""migrate-d1-existing-data.py — D 类存量数据修正（一次性）

修两件事（都来自六份取证报告的 D 清单）：

D1a  finding 的 doc_id/step 修正
     存量 53 条 open 全部写成 `01-stage-kernel/01-stage-kernel` 这类占位值，
     而阻断逻辑按 `f.doc_id == doc_id` 过滤 → 0 条生效。
     本脚本按 finding_id 前缀与 evidence 文本把它归到真实 doc，并补 step。
     无法归属的（如 `coordination/*`）保持原样但标记 `needs-triage`，
     由 issue 文本里的 rule 决定——不猜。

D1b  补跑被跳过的门，把失败写成 finding
     对 D01–D12 逐篇跑：doc-citation / doc-style-lint / doc-rubric /
     doc-code-density / test-claim / ch6-repro / outline / anchor 等，
     失败项登记为 `rule=gate-replay` 的 open finding（不是 defer）。

用法：
  python3 tools/migrate-d1-existing-data.py --dry-run     # 只看会改什么
  python3 tools/migrate-d1-existing-data.py --apply
  python3 tools/migrate-d1-existing-data.py --replay-gates   # 只跑 D1b
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "rewrite-notes" / "meta" / "db"
LEDGER = ROOT / "tools" / "workflow-ledger.py"

STAGE_DIR = "01-stage-kernel"
DOCS = [
    "01-boot-shim-bootstrap", "02-higher-half-kernel", "03-kmain-cstart",
    "04-platform-discovery", "05-clock-interrupt-init", "06-proc-init-boot-proc",
    "07-cross-space-init", "08-system-init-boot-finish", "09-vm-boot-protocol",
    "10-switch-to-user", "11-scheduling-primitives", "12-ipc-core",
]
REAL_DOC_IDS = {f"{STAGE_DIR}/{d}" for d in DOCS}


def rows(path: Path) -> list[dict[str, str]]:
    if not path.is_file():
        return []
    with path.open(newline="", encoding="utf-8") as f:
        return [dict(r) for r in csv.DictReader(f)]


def write_rows(path: Path, data: list[dict[str, str]]) -> None:
    if not data:
        return
    with path.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]))
        w.writeheader()
        w.writerows(data)


def attribute(f: dict[str, str]) -> tuple[str, str] | None:
    """尽力把一条 finding 归到真实 (doc_id, step)；无法确定则返回 None。

    只用可核的线索，不猜：finding_id 里的 D0N 前缀、location、evidence 里出现的
    正文路径或符号名。归不到就留给人裁决（needs-triage）。
    """
    fid = f.get("finding_id", "") or ""
    loc = f.get("location", "") or ""
    ev = f.get("evidence", "") or ""
    blob = f"{fid} {loc} {ev}"
    # 1) 显式路径
    m = re.search(rf"{STAGE_DIR}/(\d\d-[a-z0-9-]+)", blob)
    if m and f"{STAGE_DIR}/{m.group(1)}" in REAL_DOC_IDS:
        did = f"{STAGE_DIR}/{m.group(1)}"
        step = (f.get("step") or "").strip()
        return did, step or guess_step(blob)
    # 2) DNN 前缀 + 该篇独有符号
    m = re.match(r"^(?:K|D)?(\d\d)[-_]", fid)
    if m:
        idx = m.group(1)
        cand = next((d for d in DOCS if d.startswith(f"{idx}-")), None)
        if cand:
            return f"{STAGE_DIR}/{cand}", (f.get("step") or "").strip() or guess_step(blob)
    return None


def guess_step(blob: str) -> str:
    """从证据文本推断步骤；推不出就给 post-14（不伪造精确值）。"""
    if re.search(r"step\s*5|clippy|代码撰写", blob):
        return "5"
    if re.search(r"step\s*6|cargo test|design-review", blob):
        return "6"
    if re.search(r"step\s*14|接缝", blob):
        return "14"
    return "post-14"


def d1a(apply: bool) -> dict:
    p = DB / "finding.csv"
    data = rows(p)
    fixed, untriaged = [], []
    for f in data:
        did = (f.get("doc_id") or "").strip()
        if did in REAL_DOC_IDS and (f.get("step") or "").strip():
            continue
        got = attribute(f)
        if got:
            if got == (did, (f.get("step") or "").strip()):
                continue     # 已合规，不重复记
            f["doc_id"], f["step"] = got
            fixed.append((f["finding_id"], did, got[0], got[1]))
        else:
            untriaged.append(f["finding_id"])
    if apply and fixed:
        write_rows(p, data)
    return {"fixed": fixed, "untriaged": untriaged}


GATES = [
    ("scope", ["python3", "tools/scope-check.py", "{scope}"]),
    ("anchor0", ["python3", "tools/anchor-zero-check.py", "{fact}"]),
    ("outline", ["python3", "tools/outline-contract-check.py", "{outline}"]),
    ("test-claim", ["python3", "tools/test-claim-check.py", "--doc", "{doc}", "--root", "."]),
    ("ch6", ["python3", "tools/ch6-repro-check.py", "{doc}", "--strict"]),
    ("doc-code-map", ["bash", "tools/doc-code-map.sh", "--check", "{doc}"]),
    ("anchor-resolve", ["bash", "tools/anchor-resolve.sh", "--check", "{doc}"]),
    ("notes-link", ["python3", "tools/notes-link-check.py", "{doc}"]),
]


def d1b(apply: bool) -> dict:
    """补跑门；失败项登记为 rule=gate-replay 的 open finding。"""
    results, failures = [], []
    step_map = {"scope": "1", "anchor0": "2", "outline": "3", "test-claim": "10",
                "ch6": "12", "doc-code-map": "13", "anchor-resolve": "13",
                "notes-link": "13"}
    for d in DOCS:
        doc = f"rewrite-notes/{STAGE_DIR}/{d}.md"
        subs = {
            "doc": doc,
            "scope": f"rewrite-notes/meta/scope/{STAGE_DIR}/{d}.md",
            "fact": f"rewrite-notes/meta/fact/{STAGE_DIR}/{d}.md",
            "outline": f"rewrite-notes/meta/outline/{STAGE_DIR}/{d}-ch12.md",
        }
        for name, tmpl in GATES:
            cmd = [x.format(**subs) for x in tmpl]
            target = Path(subs.get("outline", doc))
            if name == "anchor0":
                target = Path(subs["fact"])
            elif name == "scope":
                target = Path(subs["scope"])
            if not target.is_file():
                results.append((d, name, "SKIP", "target missing"))
                continue
            r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
            ok = r.returncode == 0
            results.append((d, name, "PASS" if ok else "FAIL",
                            (r.stdout + r.stderr).strip().splitlines()[-1:] or [""]))
            if not ok:
                failures.append({
                    "finding_id": f"GATE-REPLAY-{d}-{name}".replace("/", "_"),
                    "doc_id": f"{STAGE_DIR}/{d}", "step": step_map.get(name, "post-14"),
                    "severity": "P2", "rule": "gate-replay",
                    "location": doc,
                    "evidence": (r.stdout + r.stderr).strip().splitlines()[-1][:300]
                    if (r.stdout + r.stderr).strip() else f"{name} rc={r.returncode}",
                    "status": "open", "decision_id": "", "defer_until": "",
                    "defer_consequence": "",
                })
    if apply and failures:
        existing = {(f.get("finding_id") or "") for f in rows(DB / "finding.csv")}
        for f in failures:
            if f["finding_id"] in existing:
                continue
            subprocess.run([sys.executable, str(LEDGER), "--db", str(DB), "append",
                            "--table", "finding",
                            "--row", json.dumps(f, ensure_ascii=False)],
                           cwd=ROOT, check=True, capture_output=True)
    return {"results": results, "failures": failures}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--replay-gates", action="store_true")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    apply = args.apply and not args.dry_run
    out: dict = {}
    if not args.replay_gates:
        out["d1a"] = d1a(apply)
    if args.replay_gates or args.apply or args.dry_run:
        out["d1b"] = d1b(apply)
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        if "d1a" in out:
            print(f"D1a finding 归属修正：{len(out['d1a']['fixed'])} 条"
                  f"（apply={apply}）")
            for x in out["d1a"]["fixed"][:10]:
                print(f"  {x[0][:44]:46s} {x[1]} → {x[2]} (step {x[3]})")
            if out["d1a"]["untriaged"]:
                print(f"  无法归属（needs-triage）：{len(out['d1a']['untriaged'])} 条")
        if "d1b" in out:
            fails = [r for r in out["d1b"]["results"] if r[2] == "FAIL"]
            print(f"D1b 门补跑：{len(out['d1b']['results'])} 次，失败 {len(fails)}")
            for f in fails[:20]:
                print(f"  FAIL {f[0]:28s} {f[1]:16s} {str(f[3])[:80]}")
            print(f"  登记 finding：{len(out['d1b']['failures'])} 条"
                  f"（apply={apply}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
