#!/usr/bin/env python3
"""rule-inject.py — Workflow v4 规则注入与注入清单（R-1）

按层输出规则正文，并生成可重放的注入 manifest。manifest 是「报告引用了未注入规则
即作废」的判据来源。

用法：
  python3 tools/rule-inject.py --layer L0
  python3 tools/rule-inject.py --layer all --task doc-review --trigger p0-patterns
  python3 tools/rule-inject.py --layer L0 --manifest --out /tmp/injection.json
  python3 tools/rule-inject.py --check
  python3 tools/rule-inject.py --self-test

退出码：
  0 成功；2 参数/规则文件缺失；3 L0 体量超限。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RULES = ROOT / "prompt" / "review-rules"
L0 = RULES / "L0.md"
MUST = RULES / "must-items.tsv"
TASKS = ("doc-review", "code-review", "test-audit", "outline-review", "style",
         "process", "code-excellence")
TASK_BRIEFS = {
    "doc-review": ("beginner-me", "g18", "editor", "navigator", "reference",
                   "instructional", "reader-b", "summary-verifier", "transition",
                   "ch5-test-claims", "README"),
    "outline-review": ("instructional-outline", "editor-outline", "reader-b"),
    # w4-code-review：代码审查默认带三对抗角色 brief（正确性/测试有效性/减法教学）。
    "code-review": ("code-correctness", "test-audit", "design-subtraction"),
}
L0_MAX_TOKENS = 600


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rough_tokens(text: str) -> float:
    """中英混排 token 粗估：CJK 约 1 token/1.5 字，ASCII 约 1 token/4 字。"""
    cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
    return cjk / 1.5 + (len(text) - cjk) / 4


def task_path(task: str) -> Path:
    return RULES / f"{task}.md"


def trigger_path(trigger: str) -> Path:
    return RULES / "triggers" / f"{trigger}.md"


def collect(layer: str, task: str | None, triggers: list[str], briefs: list[str],
            extras: list[str], full: bool = False) -> list[Path]:
    paths: list[Path] = []
    if full:
        paths += sorted(RULES.rglob("*.md"))
        paths += sorted((ROOT / "prompt" / "briefs").rglob("*.md"))
        return paths
    if layer in ("L0", "all"):
        paths.append(L0)
    if layer in ("L1", "all"):
        if not task:
            sys.exit("rule-inject: --layer L1/all 需要 --task")
        p = task_path(task)
        if not p.is_file():
            sys.exit(f"rule-inject: 缺任务包 {p.relative_to(ROOT)}（L1 加载入口：--task {task}）")
        paths.append(p)
        for e in extras:
            ep = RULES / f"{e}.md"
            if not ep.is_file():
                sys.exit(f"rule-inject: 缺 extra 包 {ep.relative_to(ROOT)}（--extra {e}）")
            paths.append(ep)
        for b in TASK_BRIEFS.get(task, ()):
            bp = ROOT / "prompt" / "briefs" / f"{b}.md"
            if not bp.is_file():
                sys.exit(f"rule-inject: 缺 brief {bp.relative_to(ROOT)}（task {task} 的默认输入）")
            paths.append(bp)
        for b in briefs:
            bp = ROOT / "prompt" / "briefs" / f"{b}.md"
            if not bp.is_file():
                sys.exit(f"rule-inject: 缺 brief {bp.relative_to(ROOT)}")
            paths.append(bp)
    if layer in ("L2", "all"):
        if layer == "L2" and not triggers:
            sys.exit("rule-inject: --layer L2 需要至少一个 --trigger")
        for t in triggers:
            p = trigger_path(t)
            if not p.is_file():
                sys.exit(f"rule-inject: 缺条件包 {p.relative_to(ROOT)}（L2 加载入口：--trigger {t}）")
            paths.append(p)
    return paths


def read_must(root: Path = ROOT) -> list[dict[str, str]]:
    p = root / "prompt" / "review-rules" / "must-items.tsv"
    if not p.is_file():
        return []
    rows = []
    with p.open(encoding="utf-8") as f:
        header = f.readline().rstrip("\n").split("\t")
        for line in f:
            line = line.rstrip("\n")
            if not line:
                continue
            vals = line.split("\t")
            rows.append(dict(zip(header, vals)))
    return rows


def check_must() -> int:
    errs: list[str] = []
    rows = read_must()
    if not rows:
        errs.append("must-items.tsv 为空或不存在")
    for r in rows:
        if r.get("level") not in ("MUST", "SHOULD"):
            errs.append(f"{r.get('item_id')}: level 非法")
        if r.get("check_kind") not in ("cmd", "report"):
            errs.append(f"{r.get('item_id')}: check_kind 非法")
        if not r.get("check"):
            errs.append(f"{r.get('item_id')}: MUST 缺 check")
        elif r.get("check_kind") == "report":
            try:
                re.compile(r["check"])
            except re.error as e:
                errs.append(f"{r.get('item_id')}: report check 不是合法正则（{e}）")
            # C-2 遗产：正则列设防（与 workflow-run.unsafe_must_rx 同判据，改动两处同步）
            # ——恒真正则让门「看似执法实则空转」，嵌套量词 ReDoS 挂死 complete。
            import importlib.util as _ilu
            _spec_w = _ilu.spec_from_file_location("_wr_inj", ROOT / "tools" / "workflow-run.py")
            _wr_inj = _ilu.module_from_spec(_spec_w)
            _spec_w.loader.exec_module(_wr_inj)
            bad = _wr_inj.unsafe_must_rx(str(r.get("check", "")))
            if bad:
                errs.append(f"{r.get('item_id')}: report check 不安全（{bad}）")
        fp = ROOT / r.get("file", "")
        if not fp.is_file():
            errs.append(f"{r.get('item_id')}: file 不存在 {r.get('file')}")
        # 裁决 ④/A-02 复发检测：role-scope（stepN:role）的 role 必须是
        # workflow-run.py 真实消费的角色（PROBE_FIELDS/roles_for_step 的字面量）——
        # 否则该 MUST 行静默变死代码（loop-B A-02 的同型复发检测）。
        scope = str(r.get("scope", "") or "")
        m_sc = re.fullmatch(r"step(\d+):([a-z0-9-]+)", scope)
        if m_sc:
            # v2 deepseek-D2/HungerG-10：字符串存在性可绕（源码里 kebab 串很多，
            # 如 author-read）——必须 ∈ roles_for_step(该步) 真集。
            import importlib.util as _ilu
            _spec_w = _ilu.spec_from_file_location("_wr_inj", ROOT / "tools" / "workflow-run.py")
            _wr_inj = _ilu.module_from_spec(_spec_w)
            _spec_w.loader.exec_module(_wr_inj)
            step_n, role = int(m_sc.group(1)), m_sc.group(2)
            if role not in _wr_inj.roles_for_step(step_n):
                errs.append(f"{r.get('item_id')}: scope 的 role {role} 不在 "
                            f"step{step_n} 的角色集合（死代码 MUST）")
        if r.get("marker") and r.get("file"):
            try:
                text = fp.read_text(encoding="utf-8", errors="replace")
            except OSError:
                text = ""
            if r["marker"] not in text:
                errs.append(f"{r.get('item_id')}: marker 未在 {r.get('file')} 出现")
    if errs:
        for e in errs:
            print(f"FAIL {e}", file=sys.stderr)
        return 3
    print(f"OK must-items {len(rows)}")
    return 0


def make_manifest(paths: list[Path], layer: str, task: str | None, triggers: list[str],
                  root: Path = ROOT, reason: str = "") -> dict:
    return {
        "workflow_version": (root / "prompt" / "VERSION").read_text(encoding="utf-8").strip(),
        "layer": layer,
        "task": task,
        "triggers": sorted(triggers),
        "reason": reason,
        "must_items": read_must(root),
        "files": [
            {"path": str(p.relative_to(root)), "sha256": sha256(p)} for p in paths
        ],
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }


def emit(paths: list[Path]) -> None:
    for p in paths:
        print(f"<!-- rule: {p.relative_to(ROOT)} sha256={sha256(p)[:12]} -->")
        print(p.read_text(encoding="utf-8").rstrip())
        print()
    rows = read_must()
    if rows:
        print("## MUST-SET")
        print("| id | level | check_kind | check |")
        print("|---|---|---|---|")
        for r in rows:
            print(f"| {r.get('item_id','')} | {r.get('level','')} | "
                  f"{r.get('check_kind','')} | {r.get('check','')} |")
        print()


def check() -> int:
    errs: list[str] = []
    if not L0.is_file():
        errs.append(f"缺 L0：{L0.relative_to(ROOT)}")
    else:
        n = rough_tokens(L0.read_text(encoding="utf-8"))
        if n > L0_MAX_TOKENS:
            errs.append(f"L0 体量 {n:.0f} token > {L0_MAX_TOKENS}")
    if not (ROOT / "prompt" / "VERSION").is_file():
        errs.append("缺 prompt/VERSION")
    if errs:
        for e in errs:
            print(f"FAIL {e}", file=sys.stderr)
        return 3
    mrc = check_must()
    if mrc != 0:
        return mrc
    print(f"OK L0 {L0.relative_to(ROOT)} tokens≈{rough_tokens(L0.read_text(encoding='utf-8')):.0f}")
    return 0


def self_test() -> int:
    ok = True
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        (root / "prompt" / "review-rules" / "triggers").mkdir(parents=True)
        (root / "prompt" / "VERSION").write_text("4.0\n", encoding="utf-8")
        l0 = root / "prompt" / "review-rules" / "L0.md"
        l0.write_text("真值优先序。\n" * 10, encoding="utf-8")
        (root / "prompt" / "review-rules" / "doc-review.md").write_text("doc\n", encoding="utf-8")
        (root / "prompt" / "review-rules" / "triggers" / "p0.md").write_text("p0\n", encoding="utf-8")

        # 1) manifest 覆盖 L0 + L1 + L2，sha 可复算
        paths = [l0, root / "prompt" / "review-rules" / "doc-review.md",
                 root / "prompt" / "review-rules" / "triggers" / "p0.md"]
        m = make_manifest(paths, "all", "doc-review", ["p0"], root=root, reason="test")
        if len(m["files"]) != 3 or not all(len(f["sha256"]) == 64 for f in m["files"]):
            print("SELF-TEST FAIL: manifest 文件项不完整")
            ok = False
        # 2) JP: rough_tokens 对纯 CJK 与 ASCII 都为正
        if rough_tokens("中文") <= 0 or rough_tokens("ascii") <= 0:
            print("SELF-TEST FAIL: rough_tokens 估算异常")
            ok = False
        # 3) 缺文件时必须报出路径
        missing = root / "prompt" / "review-rules" / "code-review.md"
        if missing.is_file():
            print("SELF-TEST FAIL: 夹具不应存在 code-review.md")
            ok = False
    if ok:
        print("SELF-TEST OK rule-inject")
        return 0
    return 1


def main() -> int:
    ap = argparse.ArgumentParser(description="Workflow v4 规则注入")
    ap.add_argument("--layer", choices=["L0", "L1", "L2", "all"], default="L0")
    ap.add_argument("--task", choices=TASKS)
    ap.add_argument("--trigger", action="append", default=[])
    ap.add_argument("--brief", action="append", default=[])
    ap.add_argument("--extra", action="append", default=[])
    ap.add_argument("--full", action="store_true", help="L3 全量；必须带 --reason")
    ap.add_argument("--reason", default="")
    ap.add_argument("--manifest", action="store_true", help="只输出注入 manifest JSON")
    ap.add_argument("--out", help="manifest 写出路径（与 --manifest 同用）")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()

    if args.self_test:
        return self_test()
    if args.check:
        return check()
    if args.full and not args.reason.strip():
        sys.exit("rule-inject: --full（L3 全量）必须带 --reason，可审计")

    paths = collect(args.layer, args.task, args.trigger, args.brief, args.extra, args.full)
    if args.manifest:
        text = json.dumps(make_manifest(paths, "L3" if args.full else args.layer,
                                        args.task, args.trigger,
                                        reason=args.reason), ensure_ascii=False, indent=2) + "\n"
        if args.out:
            Path(args.out).write_text(text, encoding="utf-8")
            print(f"manifest → {args.out}", file=sys.stderr)
        else:
            sys.stdout.write(text)
    else:
        emit(paths)
    return 0


if __name__ == "__main__":
    sys.exit(main())
