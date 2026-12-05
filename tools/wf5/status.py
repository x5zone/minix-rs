"""status — 只读 git 的纯函数：finding 状态、计数器、单元状态、下一步。

这个模块不写盘、不读会话库、不起子进程（git 除外），所以在任意克隆、任意路径下
算出来的状态逐字相同。证据就是 git 里的报告、修复提交、作者记录、门记录与完成记录。

规则（作者原话，见 prompt/WORKFLOW-V5-PLAN.md §1）：
  · 一轮 = 本单元全部角色在同一个 commit 上各交一份报告。只认这一种轮。
  · 一轮结束时没有 open 的 P0/P1/P2 → 计数器加一，否则归零。
  · 一轮之后单元内容有实质改动 → 归零。`P3:` 提交与作者登记的编辑不算实质改动。
  · 计数器到 2：这一轮的 P3 修完、门全绿，即收敛。
  · P3 由 `P3:` 提交结清（不回评审确认）；阻断项由提出者在之后的轮里 RESOLVED。
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass, field
from pathlib import Path

from . import artifact, config, gitview, report, table

BLOCKING = report.BLOCKING


# ---------------------------------------------------------------------------
# 规则指纹
# ---------------------------------------------------------------------------
def rule_files(root: Path) -> list[str]:
    """评审者实际读到的规则：review-rules、briefs，加上生成提示与单元表的代码。"""
    rels: list[str] = []
    for base in ("prompt/review-rules", "prompt/briefs"):
        d = root / base
        if d.is_dir():
            rels += [str(p.relative_to(root)).replace("\\", "/")
                     for p in sorted(d.rglob("*")) if p.is_file()]
    for extra in ("tools/wf5/prompt.py", "tools/wf5/table.py"):
        if (root / extra).is_file():
            rels.append(extra)
    return rels


def rules_hash(gv: gitview.GitView) -> str:
    return gv.worktree_fingerprint(rule_files(gv.root))


# ---------------------------------------------------------------------------
# 证据载入
# ---------------------------------------------------------------------------
@dataclass
class RoundInfo:
    n: int
    commit: str
    reports: dict[str, report.Report] = field(default_factory=dict)
    headers: dict[str, dict] = field(default_factory=dict)
    blocking_count: int = 0
    p3_count: int = 0
    blocking_after: bool = False
    clean_rounds: int = 0          # 这一轮结束时计数器该是多少（考虑规则/上游）
    rules_ok: bool = False
    upstream_ok: bool = False
    line_invalid: list[str] = field(default_factory=list)


@dataclass
class FindingState:
    id: str
    level: str
    location: str
    claim: str
    fix: str
    basis: list[str]
    by: str
    first_round: int
    state: str = "open"            # open / fixed / closed
    closed_by: str = ""            # resolved / p3 / waive
    closed_round: int = 0
    last_open_round: int = 0
    last_open_commit: str = ""
    open_rounds: int = 0
    fix_commit: str = ""
    location_unit: str = ""

    @property
    def blocking(self) -> bool:
        return self.level in BLOCKING


@dataclass
class UnitState:
    doc: str
    unit: str
    kind: str
    head: str
    rules: str
    rounds: list[RoundInfo]
    findings: dict[str, FindingState]
    counter: int
    status: str
    next: dict
    gates_green: bool
    missing_gates: list[str]
    failed_gates: list[str]
    upstream: dict
    upstream_ready: bool
    done_record: dict | None
    errors: list[str]

    def finding_list(self) -> list[FindingState]:
        return sorted(self.findings.values(), key=lambda f: (f.first_round, f.id))


_REPORT_NAME = re.compile(r"^r(\d{2})-([a-z0-9-]+)\.md$")


def load_rounds(gv: gitview.GitView, doc: str, unit: table.Unit,
                head: str) -> tuple[list[RoundInfo], list[str]]:
    """把证据目录里的报告按轮读出来。报告缺失、角色不全、头部与正文不符都算错误。"""
    errors: list[str] = []
    base = config.evidence_dir(doc, unit.key)
    files = [p for p in gv.list_files(head, base) if p.startswith(base + "/")]
    by_round: dict[int, dict[str, tuple[dict, report.Report, list[str]]]] = {}
    for path in files:
        name = path.rsplit("/", 1)[-1]
        m = _REPORT_NAME.match(name)
        if not m:
            continue
        n, role = int(m.group(1)), m.group(2)
        text = gv.show(head, path)
        if text is None:
            errors.append(f"报告无法读取：{path}")
            continue
        header, body = report.split_header(text)
        if header is None:
            errors.append(f"报告没有合法头部（不是证据）：{path}")
            continue
        rep, perrs = report.parse_partial(text)
        if perrs:
            errors.extend(f"{path}: {e}" for e in perrs)
            continue
        if header.get("unit") != unit.key or header.get("role") != role:
            errors.append(f"{path}: 头部 unit/role 与文件名不符")
            continue
        if header.get("round") != f"r{n:02d}":
            errors.append(f"{path}: 头部 round 与文件名不符")
            continue
        if hashlib.sha256(body.encode("utf-8")).hexdigest() != header.get("body_sha"):
            errors.append(f"{path}: 正文与头部 body_sha 不符（报告被改过）")
            continue
        by_round.setdefault(n, {})[role] = (header, rep, perrs)
    rounds: list[RoundInfo] = []
    roles = {r.name for r in unit.roles}
    for n in sorted(by_round):
        reports = by_round[n]
        if set(reports) != roles:
            errors.append(f"r{n:02d}: 角色不全（{sorted(reports)}，应为 {sorted(roles)}）")
            continue
        commits = {h.get("commit") for h, _, _ in reports.values()}
        if len(commits) != 1:
            errors.append(f"r{n:02d}: 各角色的 commit 不一致")
            continue
        ri = RoundInfo(n=n, commit=commits.pop())
        for role, (h, rep, _) in reports.items():
            ri.headers[role] = h
            ri.reports[role] = rep
        rounds.append(ri)
    if rounds and [r.n for r in rounds] != list(range(1, len(rounds) + 1)):
        errors.append("轮次编号不连续（应是 r01…rNN）")
    for a, b in zip(rounds, rounds[1:]):
        if not gv.is_ancestor(a.commit, b.commit):
            errors.append(f"r{a.n:02d} 的 commit 不是 r{b.n:02d} 的祖先")
    return rounds, errors


def load_author(gv: gitview.GitView, doc: str, head: str) -> tuple[list[dict], list[str]]:
    text = gv.show(head, config.author_path(doc))
    if not text:
        return [], []
    out: list[dict] = []
    errors: list[str] = []
    for i, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            errors.append(f"author.jsonl 第 {i} 行不是 JSON")
            continue
        if rec.get("act") not in ("waive", "edit"):
            errors.append(f"author.jsonl 第 {i} 行 act 未知：{rec.get('act')}")
            continue
        if rec["act"] == "waive" and not rec.get("finding"):
            errors.append(f"author.jsonl 第 {i} 行 waive 缺 finding")
            continue
        if rec["act"] == "edit" and not rec.get("commit"):
            errors.append(f"author.jsonl 第 {i} 行 edit 缺 commit")
            continue
        out.append(rec)
    return out, errors


# ---------------------------------------------------------------------------
# 提交分类
# ---------------------------------------------------------------------------
def _p3_commit_ok(gv: gitview.GitView, commit: str, ids: list[str],
                  levels: dict[str, str]) -> bool:
    """P3 修复提交：不带 Refs，引用的全是 P3，改动行数不超过 6 × 条数。"""
    if not ids:
        return False
    if any(levels.get(x) != "P3" for x in ids):
        return False
    add, dele = gv.numstat(commit, None)
    return add + dele <= config.P3_FIX_MAX_LINES * len(ids)


def substantive(gv: gitview.GitView, unit: table.Unit, a: str, b: str,
                levels: dict[str, str], author_edits: set[str]) -> bool:
    """(a, b] 里有没有「实质改动」：改了单元内容，且不是 P3 提交或作者登记的编辑。"""
    if a == b or not b:
        return False
    for c in gv.commits_between(a, b):
        parent = gv.parent(c)
        if artifact.content_sig(gv, unit, c) == artifact.content_sig(gv, unit, parent or ""):
            continue
        if c in author_edits:
            continue
        tr = gitview.trailers(gv.message(c))
        if tr.get("P3") and not tr.get("Refs") and _p3_commit_ok(gv, c, tr["P3"], levels):
            continue
        return True
    return False


def _fix_commit(gv: gitview.GitView, fid: str, after: str, up_to: str) -> str:
    if not after:
        return ""
    for c in gv.commits_between(after, up_to):
        if fid in gitview.trailers(gv.message(c)).get("Refs", []):
            return c
    return ""


def _p3_fix_commit(gv: gitview.GitView, unit: table.Unit, fid: str, after: str,
                   up_to: str, levels: dict[str, str]) -> str:
    if not after:
        return ""
    for c in gv.commits_between(after, up_to):
        tr = gitview.trailers(gv.message(c))
        if fid not in tr.get("P3", []):
            continue
        if not _p3_commit_ok(gv, c, tr["P3"], levels):
            continue
        parent = gv.parent(c)
        if artifact.content_sig(gv, unit, c) == artifact.content_sig(gv, unit, parent or ""):
            continue
        return c
    return ""


# ---------------------------------------------------------------------------
# 一轮的模拟
# ---------------------------------------------------------------------------
def _new_finding(st: FindingState, r: RoundInfo) -> None:
    st.first_round = r.n
    st.last_open_round = r.n
    st.last_open_commit = r.commit
    st.open_rounds = 1


def simulate(gv: gitview.GitView, doc: str, unit: table.Unit, rounds: list[RoundInfo],
             author: list[dict], rules_now: str, upstream_now: dict[str, str],
             head: str, units: dict[str, table.Unit]) -> tuple[dict[str, FindingState], int, list[str]]:
    errors: list[str] = []
    findings: dict[str, FindingState] = {}
    levels: dict[str, str] = {}
    author_edits = {r["commit"] for r in author if r.get("act") == "edit"}
    waives = [r for r in author if r.get("act") == "waive"]
    resolvers: dict[str, artifact.Resolver] = {}

    def resolver(rev: str) -> artifact.Resolver:
        if rev not in resolvers:
            resolvers[rev] = artifact.Resolver(gv, doc, unit, rev, units)
        return resolvers[rev]

    def apply_waives(rev: str) -> None:
        for w in waives:
            if not gv.is_ancestor(w.get("commit", ""), rev):
                continue
            f = findings.get(w["finding"])
            if f is not None and f.state != "closed":
                f.state, f.closed_by = "closed", "waive"

    counter = 0
    for idx, r in enumerate(rounds):
        apply_waives(r.commit)
        # 轮开始前的 commit 状态：阻断项 fixed、P3 已由提交结清
        for f in findings.values():
            if f.state != "open":
                continue
            if f.blocking:
                fc = _fix_commit(gv, f.id, f.last_open_commit, r.commit)
                if fc:
                    f.state, f.fix_commit = "fixed", fc
            else:
                pc = _p3_fix_commit(gv, unit, f.id, f.last_open_commit, r.commit, levels)
                if pc:
                    f.state, f.closed_by, f.closed_round = "closed", "p3", r.n
        # 新 finding
        new_blocking = new_p3 = 0
        for role, rep in r.reports.items():
            for fnd in rep.findings:
                fid = report.finding_id(doc, unit.key, r.n, role, fnd.claim)
                if fid in findings:
                    continue
                fs = FindingState(fid, fnd.level, fnd.location, fnd.claim, fnd.fix,
                                  list(fnd.basis), role, r.n)
                _new_finding(fs, r)
                findings[fid] = fs
                levels[fid] = fnd.level
                new_blocking += 1 if fnd.level in BLOCKING else 0
                new_p3 += 1 if fnd.level == "P3" else 0
        # 每份报告在轮开始时的未决阻断位置：这些位置上写 OK 不作数
        open_blocking_before: dict[tuple[str, str], list[str]] = {}
        for f in findings.values():
            if f.state in ("open", "fixed") and f.blocking and f.first_round < r.n:
                open_blocking_before.setdefault((f.by, f.location), []).append(f.id)
        opened_this_round: set[str] = set()
        for role, rep in r.reports.items():
            res = resolver(r.commit)
            for v in rep.verdicts:
                loc = res.resolve(v.location)
                if loc is None:
                    r.line_invalid.append(f"{role}: 位置 {v.location} 不是本单元或上游的真实位置")
                    continue
                loc_unit, loc_art, loc_pos = loc
                loc_id = loc_pos.id
                if v.verdict == "OK":
                    mine = [f.id for f in findings.values()
                            if f.by == role and f.location == loc_id and f.blocking
                            and f.state != "closed" and f.first_round <= r.n]
                    if mine:
                        r.line_invalid.append(
                            f"{role}: {loc_id} 的 OK 不作数（你在该位置有未决的阻断 finding："
                            + ", ".join(mine) + "）")
                    continue
                if v.verdict == "OPEN" and not v.finding_id:
                    same = [f for f in findings.values()
                            if f.by == role and f.location == loc_id and f.first_round == r.n]
                    if not same:
                        r.line_invalid.append(
                            f"{role}: {loc_id} 的 OPEN 没有对应的 finding（问题必须写成 finding 行）")
                    continue
                fid = v.finding_id
                f = findings.get(fid)
                if f is None:
                    r.line_invalid.append(f"{role}: {v.verdict} 引用的 {fid} 不存在")
                    continue
                if f.by != role:
                    r.line_invalid.append(f"{role}: {v.verdict} 只能由提出者（{f.by}）做出")
                    continue
                if loc_id != f.location:
                    r.line_invalid.append(
                        f"{role}: {v.verdict} 的位置 {loc_id} 与 finding 的位置 {f.location} 不一致")
                    continue
                if v.verdict == "RESOLVED":
                    if not f.blocking:
                        r.line_invalid.append(f"{role}: {fid} 是 P3，由 `P3:` 提交结清，不要写 RESOLVED")
                        continue
                    if f.first_round >= r.n:
                        r.line_invalid.append(
                            f"{role}: {fid} 不能在同一轮里结清自己刚报的 finding")
                        continue
                    fc = _fix_commit(gv, fid, f.last_open_commit, r.commit)
                    if not fc:
                        r.line_invalid.append(
                            f"{role}: {fid} 还没有 `Refs: {fid}` 的修复提交，RESOLVED 不作数")
                        continue
                    if not artifact.quote_ok(loc_art, loc_pos, v.quote):
                        r.line_invalid.append(
                            f"{role}: {fid} 的 RESOLVED 引文不在 {loc_id} 的当前文本里，"
                            "或不唯一（至少 8 个非空白字符）")
                        continue
                    f.state, f.closed_by, f.closed_round, f.fix_commit = "closed", "resolved", r.n, fc
                    continue
                # OPEN：维持
                if f.first_round >= r.n:
                    continue          # 同一轮报出的 finding：位置用 OPEN 标出，正常，不重复计数
                if f.state == "closed":
                    r.line_invalid.append(
                        f"{role}: {fid} 已经结清，不要再写 OPEN；新问题写一条新 finding")
                    continue
                f.state = "open"
                f.last_open_round = r.n
                f.last_open_commit = r.commit
                if fid not in opened_this_round:
                    opened_this_round.add(fid)
                    f.open_rounds += 1
        # 位置覆盖（只要求本单元自己的位置）
        for role, rep in r.reports.items():
            res = resolver(r.commit)
            if res.own is None:
                continue
            cov: set[str] = set()
            for v in rep.verdicts:
                loc = res.resolve(v.location)
                if loc is None or loc[0] != unit.key:
                    continue
                cov.add(loc[2].id)
            missing = [p.id for p in res.own.positions if p.id not in cov]
            if missing:
                r.line_invalid.append(f"{role}: 缺 verdict 的位置：" + ", ".join(missing))
        r.blocking_count = new_blocking
        r.p3_count = new_p3
        r.blocking_after = any(f.state in ("open", "fixed") and f.blocking
                               for f in findings.values())
        r.rules_ok = all(h.get("rules") == rules_now for h in r.headers.values())
        r.upstream_ok = all(h.get("upstream") == upstream_now for h in r.headers.values())
        if idx > 0 and substantive(gv, unit, rounds[idx - 1].commit, r.commit,
                                   levels, author_edits):
            counter = 0
        if not (r.rules_ok and r.upstream_ok):
            counter = 0
        elif r.blocking_after:
            counter = 0
        else:
            counter += 1
        r.clean_rounds = counter
    # 以 HEAD 为准更新一次：最后一轮之后的变化
    apply_waives(head)
    for f in findings.values():
        if f.state == "open" and f.blocking:
            fc = _fix_commit(gv, f.id, f.last_open_commit, head)
            if fc:
                f.state, f.fix_commit = "fixed", fc
        elif f.state == "open" and not f.blocking:
            pc = _p3_fix_commit(gv, unit, f.id, f.last_open_commit, head, levels)
            if pc:
                f.state, f.closed_by = "closed", "p3"
    if rounds and substantive(gv, unit, rounds[-1].commit, head, levels, author_edits):
        counter = 0
    return findings, counter, errors


# ---------------------------------------------------------------------------
# 门
# ---------------------------------------------------------------------------
def gate_binding(gv: gitview.GitView, doc: str, unit: table.Unit, rules: str,
                 units: dict[str, table.Unit]) -> dict:
    """门的绑定：内容指纹、上游指纹、规则指纹、门工具自身的哈希。"""
    binding: dict[str, str] = {
        "content": artifact.content_sig(gv, unit, "HEAD"),
        "rules": rules,
    }
    for ik in unit.inputs:
        iu = units.get(ik)
        if iu is not None:
            binding[f"input:{ik}"] = artifact.content_sig(gv, iu, "HEAD")
    if unit.kind == "design":
        binding["os@HEAD"] = gv.tree_id("HEAD", "os")
        binding["doc_code_ref"] = gv.blob("HEAD", "rewrite-notes/meta/db/doc_code_ref.csv") or ""
        try:
            from . import regress_gate
            for sf in regress_gate.scope_files(unit.path):
                binding[sf] = gv.blob("HEAD", sf) or ""
        except Exception:
            pass
    for g in unit.gates:
        if g.internal:
            binding[f"gate:{g.name}"] = "internal"
        elif len(g.argv) > 1:
            tool = gv.root / g.argv[1]
            if tool.is_file():
                binding[f"gate:{g.name}"] = hashlib.sha256(tool.read_bytes()).hexdigest()
    return binding


def gate_state(gv: gitview.GitView, doc: str, unit: table.Unit,
               rules: str, units: dict[str, table.Unit]) -> tuple[bool, list[str], list[str]]:
    """(全绿, 缺的门, 失败的门)。记录按内容绑定，与 HEAD 位置无关。"""
    binding = gate_binding(gv, doc, unit, rules, units)
    base = config.gate_dir(doc, unit.key)
    files = [p for p in gv.list_files("HEAD", base) if p.startswith(base + "/")]
    recs: dict[str, list[dict]] = {}
    for path in files:
        text = gv.show("HEAD", path)
        if not text:
            continue
        try:
            rec = json.loads(text)
        except json.JSONDecodeError:
            continue
        recs.setdefault(rec.get("gate", ""), []).append(rec)
    missing: list[str] = []
    failed: list[str] = []
    for g in unit.gates:
        mine = [r for r in recs.get(g.name, []) if r.get("binding") == binding]
        if not mine:
            missing.append(g.name)
        elif not any(r.get("rc") == 0 for r in mine):
            failed.append(g.name)
    return (not missing and not failed), missing, failed


# ---------------------------------------------------------------------------
# 一个单元的状态
# ---------------------------------------------------------------------------
def unit_state(doc: str, key: str, root: Path | None = None,
               gv: gitview.GitView | None = None,
               units: dict[str, table.Unit] | None = None) -> UnitState:
    root = Path(root) if root else config.root()
    gv = gv or gitview.GitView(root)
    head = gv.head()
    units = units if units is not None else table.units_for(doc)
    unit = units[key]
    rules = rules_hash(gv)
    rounds, errors = load_rounds(gv, doc, unit, "HEAD")
    author, aerrs = load_author(gv, doc, "HEAD")
    errors += aerrs
    upstream_now = {ik: artifact.content_sig(gv, units[ik], "HEAD")
                    for ik in unit.inputs if ik in units}
    findings, counter, serrs = simulate(gv, doc, unit, rounds, author, rules,
                                        upstream_now, head, units)
    errors += serrs
    ok, missing, failed = gate_state(gv, doc, unit, rules, units)
    up_states = {ik: unit_state(doc, ik, root, gv, units) for ik in unit.inputs if ik in units}
    upstream_ready = all(s.status == "done" for s in up_states.values())
    done_text = gv.show("HEAD", config.done_path(doc, key))
    done_rec = None
    if done_text:
        try:
            done_rec = json.loads(done_text)
        except json.JSONDecodeError:
            errors.append("done.json 不是合法 JSON")
    handoff = gv.show("HEAD", config.handoff_path(doc, key)) is not None
    author_edits = {r["commit"] for r in author if r.get("act") == "edit"}
    levels = {f.id: f.level for f in findings.values()}

    status = "in_review"
    if errors:
        status = "evidence_broken"
    elif done_rec is not None:
        done_commit = str(done_rec.get("commit", ""))
        if (done_commit and gv.is_ancestor(done_commit, head)
                and not substantive(gv, unit, done_commit, head, levels, author_edits)):
            status = "done"
        else:
            status = "changed_after_done"
    elif handoff or len(rounds) >= config.ROUNDS_MAX:
        status = "handed_off"
    else:
        need_author = [f for f in findings.values()
                       if f.state in ("open", "fixed") and f.blocking
                       and f.open_rounds >= config.OPEN_MAX]
        if need_author:
            status = "needs_author"
    # 下一步
    nxt: dict = {"action": "", "reason": ""}
    open_fix = [f for f in findings.values() if f.state in ("open", "fixed")]
    open_only = [f for f in open_fix if f.state == "open"]
    fixed_only = [f for f in open_fix if f.state == "fixed"]
    if status in ("evidence_broken",):
        nxt = {"action": "author", "reason": "证据损坏：" + errors[0]}
    elif status == "done":
        nxt = {"action": "done", "reason": "单元已完成"}
    elif status == "changed_after_done":
        nxt = {"action": "round", "reason": "完成之后有实质改动，要重新评审"}
    elif status == "handed_off":
        nxt = {"action": "handoff", "reason": "轮数用尽或已移交"}
    elif status == "needs_author":
        ids = [f.id for f in findings.values()
               if f.state in ("open", "fixed") and f.blocking
               and f.open_rounds >= config.OPEN_MAX]
        nxt = {"action": "author", "reason": "同一条阻断项已三次维持 OPEN：" + ", ".join(ids)}
    elif open_only:
        nxt = {"action": "fix",
               "findings": [{"id": f.id, "level": f.level, "location": f.location,
                             "claim": f.claim, "fix": f.fix, "state": f.state,
                             "fix_commit": f.fix_commit, "by": f.by} for f in open_only]}
    elif fixed_only:
        nxt = {"action": "round",
               "reason": "有已修复、等提出者确认的 finding：" + ", ".join(f.id for f in fixed_only),
               "confirm": [f.id for f in fixed_only]}
    elif not upstream_ready:
        bad = [ik for ik, s in up_states.items() if s.status != "done"]
        nxt = {"action": "upstream", "reason": "上游单元未完成：" + ", ".join(bad)}
    elif counter >= config.CLEAN_ROUNDS_NEEDED:
        nxt = {"action": "done",
               "reason": f"连续 {counter} 轮没有 P0/P1/P2，且没有未结 finding"}
    else:
        why = []
        if rounds:
            r = rounds[-1]
            if not r.rules_ok:
                why.append("规则在上一轮之后变了")
            if not r.upstream_ok:
                why.append("上游在上一轮之后变了")
        if rounds and substantive(gv, unit, rounds[-1].commit, head, levels, author_edits):
            why.append("最后一轮之后有实质提交")
        nxt = {"action": "round",
               "reason": "；".join(why) or f"还差 {config.CLEAN_ROUNDS_NEEDED - counter} 轮洁净轮"}
    return UnitState(doc=doc, unit=key, kind=unit.kind, head=head, rules=rules,
                     rounds=rounds, findings=findings, counter=counter, status=status,
                     next=nxt, gates_green=ok, missing_gates=missing, failed_gates=failed,
                     upstream=upstream_now, upstream_ready=upstream_ready,
                     done_record=done_rec, errors=errors)


def doc_state(doc: str, root: Path | None = None,
              units: dict[str, table.Unit] | None = None) -> dict[str, UnitState]:
    gv = gitview.GitView(Path(root) if root else config.root())
    units = units if units is not None else table.units_for(doc)
    return {k: unit_state(doc, k, root, gv, units) for k in units}


def doc_next(doc: str, root: Path | None = None,
             units: dict[str, table.Unit] | None = None) -> dict:
    """整篇的下一步：按单元顺序找第一个没完成的单元。"""
    units = units if units is not None else table.units_for(doc)
    states = doc_state(doc, root, units)
    order = list(units)
    for k in order:
        st = states[k]
        if st.status != "done":
            out = {"unit": k, "status": st.status, **st.next}
            return out
    return {"unit": "", "status": "done", "action": "done", "reason": "全部单元完成"}
