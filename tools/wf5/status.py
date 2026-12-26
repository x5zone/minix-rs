"""status — 只读 git 的纯函数：finding 状态、计数器、单元状态、下一步。

这个模块不写盘、不读会话库、不起子进程（git 除外），所以在任意克隆、任意路径下
算出来的状态逐字相同。证据就是 git 里的报告、每轮 plan、修复提交、作者记录、门记录与完成记录。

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
import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

from . import artifact, config, gitview, positions, report, table

BLOCKING = report.BLOCKING

# P3 主张里出现这些词时，纯空白变更才算「改到了」。只在 P3 路径上生效：
# 开这个口子是因为「缺一个空格」这类问题唯一正确的修法就是空白变更；
# 阻断项不走这里（见 _p3_commit_ok）。
_WS_CLAIM = re.compile(r"空格|空白|间距|缩进|换行|空行")
# 主张本身是「命名/文风」类时，修复的正确形态可能就是改标题——位置 id 随标题
# 变化，`_location_changed` 恒假，finding 会永久卡在 open。只对这类主张启用
# 「位置消失也算修复」；「删掉这段」一类主张不享受（test_round2 的既有用例
# 要求删除掩盖问题必须继续被判 open）。
_RENAME_CLAIM = re.compile(r"禁用词|改名|更名|标题|命名用词|措辞")


# ---------------------------------------------------------------------------
# 规则指纹
# ---------------------------------------------------------------------------
def rule_files(root: Path) -> list[str]:
    """评审者读到的规则，加上生成提示、单元表与内建门（判据在代码里）。"""
    rels: list[str] = []
    for base in ("prompt/review-rules", "prompt/briefs"):
        d = root / base
        if d.is_dir():
            rels += [str(p.relative_to(root)).replace("\\", "/")
                     for p in sorted(d.rglob("*")) if p.is_file()]
    for extra in ("tools/wf5/prompt.py", "tools/wf5/table.py", "tools/wf5/gates.py",
                  "tools/wf5/must.py", "tools/wf5/positions.py", "tools/wf5/codeset.py"):
        if (root / extra).is_file():
            rels.append(extra)
    return rels


def rules_hash(gv: gitview.GitView, head: str | None = None) -> str:
    """规则指纹：从 **HEAD 的 blob** 算，不读工作区。

    读工作区会让同一 HEAD 在不同克隆/不同时刻给出不同状态（脏工作区翻指纹 ⇒ 计数器归零），
    正是计划 §1.7 承诺「只读 git、任意克隆同结果」被破坏的地方。工作区脏由开轮的
    dirty 检查负责，不进状态判定。
    """
    cur_head = gv._sha(head) if head else gv.head()
    head = cur_head
    cache = getattr(gv, "_rules_hash_cache", None)
    if cache is None:
        cache = {}
        gv._rules_hash_cache = cache                  # type: ignore[attr-defined]
    if cur_head in cache:
        return cache[cur_head]
    h = hashlib.sha256()
    rfiles = rule_files(gv.root)
    gv.prefetch_blobs([(cur_head, rel) for rel in rfiles])
    for rel in rfiles:
        blob = gv.blob(cur_head, rel)
        h.update(rel.encode("utf-8"))
        if blob is not None:
            h.update(blob.encode("utf-8"))
        else:
            h.update(b"\0missing")
    out = h.hexdigest()[:16]
    cache[cur_head] = out
    return out


# ---------------------------------------------------------------------------
# 证据载入
# ---------------------------------------------------------------------------
@dataclass
class RoundInfo:
    n: int
    commit: str
    reports: dict[str, report.Report] = field(default_factory=dict)
    headers: dict[str, dict] = field(default_factory=dict)
    model: str = ""
    role_models: dict[str, str] = field(default_factory=dict)
    granularity: str = "coarse"
    blocking_count: int = 0
    p3_count: int = 0
    blocking_after: bool = False
    clean_rounds: int = 0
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
    warnings: list[str] = field(default_factory=list)
    code_delta: dict = field(default_factory=dict)
    clean_round_models: list[dict] = field(default_factory=list)

    def finding_list(self) -> list[FindingState]:
        return sorted(self.findings.values(), key=lambda f: (f.first_round, f.id))


_REPORT_NAME = re.compile(r"^r(\d{2,3})-([a-z0-9-]+)\.md$")
# 只把真正的证据文件算进「删除/改名即损坏」：杂文件（比如误放的 notes.md）不算证据。
_EVIDENCE_NAME = re.compile(r"^(?:r\d{2,3}-[a-z0-9-]+\.md|r\d{2,3}\.plan\.json|"
                            r"done\.json|handoff\.json|attempts\.jsonl)$")


def _is_evidence_path(path: str) -> bool:
    name = path.rsplit("/", 1)[-1]
    if _EVIDENCE_NAME.match(name):
        return True
    return "/gates/" in path and name.endswith(".json")
_SHA40 = re.compile(r"[0-9a-f]{40}")


def load_rounds(gv: gitview.GitView, doc: str, unit: table.Unit,
                head: str) -> tuple[list[RoundInfo], list[str], list[str]]:
    """把证据目录里的报告按轮读出来，并核对每轮的 plan。

    报告与 plan 都必须「只由一个提交引入，且此后没被改过」；轮提交必须是 HEAD 历史里的
    40 位 sha。任何一条不成立都算证据损坏（不放行）。
    """
    errors: list[str] = []
    warnings: list[str] = []
    base = config.evidence_dir(doc, unit.key)
    roles = {r.name for r in unit.roles}
    # 证据被删除/改名也是篡改：删掉最后一轮就能让状态回到 done（第 2 轮 A2-5）。
    # 不是本单元角色的报告只是杂文件（下方 warnings 会忽略），删它不算证据损坏。
    def _deleted_evidence(x: str) -> bool:
        if not (x.startswith(base + "/") and _is_evidence_path(x)):
            return False
        m = _REPORT_NAME.match(x.rsplit("/", 1)[-1])
        return not (m and m.group(2) not in roles)

    with gv.at_head(head):
        deleted = [x for x in gv.deleted_paths(base, head=head) if _deleted_evidence(x)]
        if deleted:
            errors.append("证据目录里有被删除/改名的文件：" + ", ".join(deleted[:5]))
        files = [p for p in gv.list_files(head, base) if p.startswith(base + "/")]
        report_files: list[tuple[int, str, str]] = []
        prefetch_pairs: list[tuple[str, str]] = []
        for path in files:
            name = path.rsplit("/", 1)[-1]
            m = _REPORT_NAME.match(name)
            if not m:
                continue
            n, role = int(m.group(1)), m.group(2)
            if role not in roles:
                warnings.append(f"忽略不是本单元角色的报告：{path}")
                continue
            report_files.append((n, role, path))
            prefetch_pairs.append((head, path))
        if report_files:
            max_n = max(n for n, _, _ in report_files)
            for n in range(1, max_n + 1):
                prefetch_pairs.append((head, config.plan_path(doc, unit.key, n)))
        gv.prefetch_blobs(prefetch_pairs)
        by_round: dict[int, dict[str, tuple[dict, report.Report]]] = {}
        for n, role, path in report_files:
            text = gv.show(head, path)
            if text is None:
                errors.append(f"报告无法读取：{path}")
                continue
            header, body = report.split_header(text)
            if header is None:
                errors.append(f"报告没有合法头部（不是证据）：{path}")
                continue
            if not report.has_end_marker(body):
                errors.append(f"{path}: 报告最后一行不是 {report.END_MARKER}")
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
            adds = gv.added_commits(path, head=head)
            if len(adds) != 1:
                errors.append(f"{path}: 报告必须有且只有一个引入提交（现 {len(adds)} 个）")
                continue
            if not gv.blob_matches_add(path, adds[0], head):
                errors.append(f"{path}: 报告在入库后被改过（证据不再是只读）")
                continue
            by_round.setdefault(n, {})[role] = (header, rep)
        rounds: list[RoundInfo] = []
        for n in sorted(by_round):
            reports = by_round[n]
            if set(reports) != roles:
                errors.append(f"r{n:02d}: 角色不全（{sorted(reports)}，应为 {sorted(roles)}）")
                continue
            commits = {h.get("commit") for h, _ in reports.values()}
            if len(commits) != 1:
                errors.append(f"r{n:02d}: 各角色的 commit 不一致")
                continue
            commit = str(commits.pop())
            for role, (h, _rep) in reports.items():
                adds = gv.added_commits(f"{base}/r{n:02d}-{role}.md", head=head)
                if adds and not gv.is_ancestor(commit, adds[0], head=head):
                    errors.append(f"r{n:02d}/{role}: 报告在轮提交之前就入库了（引入提交不是轮提交的后代）")
            if not _SHA40.fullmatch(commit):
                errors.append(f"r{n:02d}: 轮提交不是 40 位 sha（{commit[:20]}）")
                continue
            if not gv.is_ancestor(commit, head, head=head):
                errors.append(f"r{n:02d}: 轮提交不是 HEAD 的祖先")
                continue
            ri = RoundInfo(n=n, commit=commit)
            for role, (h, rep) in reports.items():
                ri.headers[role] = h
                ri.reports[role] = rep
                if h.get("position_granularity") == "fine":
                    ri.granularity = "fine"
            # 每轮 plan：存在、与报告头一致、只读
            ppath = config.plan_path(doc, unit.key, n)
            ptext = gv.show(head, ppath)
            if ptext is None:
                errors.append(f"r{n:02d}: 缺本轮 plan（{ppath}）")
            else:
                try:
                    plan = json.loads(ptext)
                except json.JSONDecodeError:
                    plan = None
                    errors.append(f"r{n:02d}: plan.json 不是合法 JSON")
                if plan is not None and not isinstance(plan, dict):
                    errors.append(f"r{n:02d}: plan 不是 JSON 对象")
                if isinstance(plan, dict):
                    ri.model = str(plan.get("model") or "")
                    if plan.get("doc") != doc or plan.get("unit") != unit.key:
                        errors.append(f"r{n:02d}: plan 的 doc/unit 与本单元不符")
                    if not str(plan.get("round_id", "")).startswith(f"r{n:02d}-"):
                        errors.append(f"r{n:02d}: plan 的 round_id 与轮次号不符")
                    if plan.get("head") != commit:
                        errors.append(f"r{n:02d}: plan 的 head 与报告头不一致")
                    proles = plan.get("roles")
                    if not isinstance(proles, dict):
                        errors.append(f"r{n:02d}: plan 的 roles 不是对象")
                        proles = {}
                    for rname, rp in proles.items():
                        if isinstance(rp, dict) and rp.get("model"):
                            ri.role_models[str(rname)] = str(rp["model"])
                    for role, h in ri.headers.items():
                        rp = proles.get(role)
                        if not isinstance(rp, dict):
                            errors.append(f"r{n:02d}/{role}: plan 缺这个角色的条目")
                            continue
                        if rp.get("head") != commit:
                            errors.append(f"r{n:02d}/{role}: plan 的 head 与报告头不一致")
                        if rp.get("dispatch") != h.get("dispatch"):
                            errors.append(f"r{n:02d}/{role}: plan 的派发号与报告头不一致")
                        # plan 的 out_rel 必须指向本轮报告：新记录是收货路径（评审者写的地方，
                        # 引擎验收后自己写证据），旧记录是证据路径本身（历史证据不追溯）。
                        allowed_out = {config.intake_path(doc, unit.key, n, role),
                                       f"{base}/r{n:02d}-{role}.md"}
                        if rp.get("out_rel") not in allowed_out:
                            errors.append(f"r{n:02d}/{role}: plan 的 out_rel 不是本轮报告路径")
                        if rp.get("read_shas") is None:
                            errors.append(f"r{n:02d}/{role}: plan 缺 read_shas")
                    padds = gv.added_commits(ppath, head=head)
                    if len(padds) != 1:
                        errors.append(f"r{n:02d}: plan 必须有且只有一个引入提交")
                    elif not gv.blob_matches_add(ppath, padds[0], head):
                        errors.append(f"r{n:02d}: plan 在入库后被改过")
            rounds.append(ri)
        if rounds and [r.n for r in rounds] != list(range(1, len(rounds) + 1)):
            errors.append("轮次编号不连续（应是 r01…rNN）")
        for a, b in zip(rounds, rounds[1:]):
            if a.commit == b.commit:
                errors.append(f"r{a.n:02d} 与 r{b.n:02d} 的轮提交相同（复制旧轮）")
            elif not gv.is_ancestor(a.commit, b.commit, head=head):
                errors.append(f"r{a.n:02d} 的 commit 不是 r{b.n:02d} 的祖先")
        return rounds, errors, warnings


def load_author(gv: gitview.GitView, doc: str, head: str) -> tuple[list[dict], list[str]]:
    """作者记录：每条都必须带真实消息号与摘要串（形状检查；内容由 done/audit 在线复核）。

    作者记录也是证据：被删除/改名即证据损坏。不查这一条，删掉 `author.jsonl` 就能
    静默撤销豁免与作者编辑（实测：finding 从 closed 变回 open、状态回退，无任何报错）。
    """
    head = gv._sha(head)
    cache = getattr(gv, "_author_cache", None)
    if cache is None:
        cache = {}
        gv._author_cache = cache                      # type: ignore[attr-defined]
    ckey = (doc, head)
    if ckey in cache:
        cached_out, cached_errs = cache[ckey]
        return list(cached_out), list(cached_errs)
    rel = config.author_path(doc)
    parent_dir = rel.rsplit("/", 1)[0] if "/" in rel else "."
    if rel in gv.deleted_paths(parent_dir, head=head):
        res_err = ([], [f"作者记录被删除或改名：{rel}"])
        cache[ckey] = res_err
        return [], list(res_err[1])
    text = gv.show(head, rel)
    if not text:
        cache[ckey] = ([], [])
        return [], []
    out: list[dict] = []
    errors: list[str] = []
    adds = gv.added_commits(rel, head=head)
    if len(adds) > 1:
        errors.append(f"作者记录被删除后重建过（引入提交 {len(adds)} 个）：{rel}")
    for i, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            errors.append(f"author.jsonl 第 {i} 行不是 JSON")
            continue
        if not isinstance(rec, dict):
            errors.append(f"author.jsonl 第 {i} 行不是 JSON 对象")
            continue
        act = rec.get("act")
        if act not in ("waive", "waive-editorial", "edit", "resume"):
            errors.append(f"author.jsonl 第 {i} 行 act 未知：{act}")
            continue
        digest = str(rec.get("digest") or "").strip()
        # resume 的摘要串就是「恢复 <单元>」这一行本身；短单元名（fact/code/seam/ch7）
        # 不足 8 字符，不能因此把整篇判成证据损坏（对抗评审的 reproducer）。
        min_len = 0 if act == "resume" else 8
        if len(digest) < min_len or not rec.get("mid"):
            errors.append(f"author.jsonl 第 {i} 行缺消息号或摘要串（至少 {min_len} 个字符）")
            continue
        if not rec.get("commit"):
            errors.append(f"author.jsonl 第 {i} 行缺 commit")
            continue
        if not gv.is_ancestor(str(rec["commit"]), head, head=head):
            errors.append(f"author.jsonl 第 {i} 行的提交不是 HEAD 的祖先")
            continue
        if act == "waive" and not rec.get("finding"):
            errors.append(f"author.jsonl 第 {i} 行 waive 缺 finding")
            continue
        out.append(rec)
    cache[ckey] = (out, errors)
    return list(out), list(errors)


# ---------------------------------------------------------------------------
# 提交分类
# ---------------------------------------------------------------------------
def _resolver(gv: gitview.GitView, doc: str, unit: table.Unit, rev: str,
              units: dict[str, table.Unit],
              granularity: str = "coarse") -> artifact.Resolver:
    cache = getattr(gv, "_wf5_resolvers", None)
    if cache is None:
        cache = {}
        gv._wf5_resolvers = cache                  # type: ignore[attr-defined]
    gran = "fine" if granularity == "fine" else "coarse"
    key = (doc, unit.key, rev, gran)
    if key not in cache:
        cache[key] = artifact.Resolver(gv, doc, unit, rev, units, gran)
    return cache[key]


def _granularity_for_location(location: str) -> str:
    """根据 finding 的位置字符串推断应查哪套位置（兼容历史轮与新轮混存）。"""
    if "¶" in location:
        return "fine"
    if location.startswith("os/") and "#" in location:
        return "fine"
    return "coarse"


def _ws_only(old_text: str, new_text: str) -> bool:
    """两个位置文本的差别只有空白（去空白后完全相同，但原文不同）。

    P3 主张本身就是空格/缩进问题时，正确的修法只能是纯空白变更。这条判定只在
    P3 路径上开（见 `_p3_commit_ok`），阻断项仍按「只差空白不算改动」处理：
    「加空格 + 旧引文」的假修复必须继续被拒。
    """
    if old_text == new_text:
        return False
    return re.sub(r"\s+", "", old_text) == re.sub(r"\s+", "", new_text)


def _location_changed(gv: gitview.GitView, doc: str, unit: table.Unit, commit: str,
                      location: str, units: dict[str, table.Unit],
                      allow_ws: bool = False, granularity: str = "") -> bool:
    """这个提交有没有实质改动该 finding 所在位置的文本。

    「只差空白」不算改动：给长句加一个空格、把段落重排成同一行集合，都不改变内容。
    旧实现是裸文本比较（尾随空格也算「真改」），实测可以让「加空格 + 旧引文」的假修复
    结清 finding（P0），同时让 RESOLVED 永远到不了（引文不是新增行）——同一个 bug 的
    两个方向。位置在修复提交里消失时不在这里判（见 README「已知残余」）。

    `allow_ws=True` 只给 P3 用：主张本身是空白/缩进类问题时，纯空白变更就是修复。
    """
    cache = getattr(gv, "_loc_changed_cache", None)
    if cache is None:
        cache = {}
        gv._loc_changed_cache = cache                 # type: ignore[attr-defined]
    gran = granularity or _granularity_for_location(location)
    ckey = (doc, unit.key, unit.path, unit.kind, unit.chapters, commit, location, allow_ws, gran)
    if ckey in cache:
        return cache[ckey]
    parent = gv.parent(commit, head=commit)
    if not parent:
        cache[ckey] = False
        return False
    if gv.parent_count(commit, head=commit) == 1:
        paths_c = gv.changed_paths(commit)
        if not (gran == "fine" and unit.kind == "design" and any(p.startswith("os/") for p in paths_c)):
            rel_paths = {unit.path} | {units[ik].path for ik in unit.inputs if ik in units}
            if not (rel_paths & set(paths_c)):
                cache[ckey] = False
                return False
    try:
        a = _resolver(gv, doc, unit, commit, units, gran)
        b = _resolver(gv, doc, unit, parent, units, gran)
        la, lb = a.resolve(location), b.resolve(location)
        if la is None or lb is None:
            cache[ckey] = False
            return False
        # 同一归属单元、同一位置编号：本地 §1.1 被删后不能拿上游 §1.1 冒充「位置变了」
        if la[0] != lb[0] or la[2].id != lb[2].id:
            cache[ckey] = False
            return False
        old_text = artifact.position_text(lb[1], lb[2])
        new_text = artifact.position_text(la[1], la[2])
        added, deleted = _text_changes(old_text, new_text)
        res = True if (added or deleted) else (allow_ws and _ws_only(old_text, new_text))
        cache[ckey] = res
        return res
    except Exception:
        cache[ckey] = False
        return False


def _design_code_changed(gv: gitview.GitView, commit: str) -> bool:
    """design 单元的修复也可以只改 os/ 代码（旧 `_design_code_changed` 的语义）。

    design-review 的 finding 常常是设计文档对代码的偏离；把修复绑死在设计文档文本上
    会让真正的代码修复永远结不清（第 3 轮 P1）。
    """
    return (gv.parent_count(commit, head=commit) == 1
            and any(p.startswith("os/") for p in gv.changed_paths(commit)))


def _code_changed_between(gv: gitview.GitView, a: str, b: str, head: str | None = None) -> bool:
    commits = gv.commits_between(a, b, head=head)
    if len(commits) > 1:
        gv.prefetch_changed_paths(commits)
    return any(p.startswith("os/")
               for c in commits
               for p in gv.changed_paths(c))


def _text_lines(text: str) -> set[str]:
    return {gitview.norm_ws(x) for x in text.splitlines() if gitview.norm_ws(x)}


def _text_changes(old_text: str, new_text: str) -> tuple[list[str], list[str]]:
    """位置文本的实质增删行：只差空白的行不算新增/删除。

    这样「给长句加一个空格再引用旧句」不会因为整行被 git 标成 + 而蒙混过关
    （第 3 轮 A2-2 / D-5）。
    """
    old_lines = [x for x in old_text.splitlines() if gitview.norm_ws(x)]
    new_lines = [x for x in new_text.splitlines() if gitview.norm_ws(x)]
    old_norm = _text_lines(old_text)
    new_norm = _text_lines(new_text)
    added = [x for x in new_lines if gitview.norm_ws(x) not in old_norm]
    deleted = [x for x in old_lines if gitview.norm_ws(x) not in new_norm]
    return added, deleted


def quote_new(gv: gitview.GitView, doc: str, unit: table.Unit,
              location: str, last_open_commit: str, new_commit: str, quote: str,
              units: dict[str, table.Unit]) -> tuple[bool, str]:
    """RESOLVED 的引文是不是这次修复「新」写出来的。

    三条：位置在区间内真的有净变化；引文在当前位置文本里；引文出现在位置文本的实质
    新增行里，或者这次修复是纯删句（没有实质新增行，允许引用幸存下来的原文）。
    只差空白的行不算新增；design 单元允许「只改 os/ 代码」的修复，此时引文只要求在
    当前位置文本里（代码 diff 才是修复证据）。
    """
    gran = _granularity_for_location(location)
    a = _resolver(gv, doc, unit, last_open_commit, units, gran)
    b = _resolver(gv, doc, unit, new_commit, units, gran)
    la, lb = a.resolve(location), b.resolve(location)
    if la is None or lb is None:
        return False, "位置在两次提交之一里解析不到"
    if la[0] != lb[0] or la[2].id != lb[2].id:
        return False, "位置在区间里换了归属或编号"
    old_text = artifact.position_text(la[1], la[2])
    new_text = artifact.position_text(lb[1], lb[2])
    code_changed = unit.kind == "design" and _code_changed_between(
        gv, last_open_commit, new_commit, head=new_commit)
    if old_text == new_text and not code_changed:
        return False, "位置在区间内没有净变化（修了又回退？）"
    q = gitview.norm_ws(quote)
    if q not in gitview.norm_ws(new_text):
        return False, "引文不在位置的当前文本里"
    added, deleted = _text_changes(old_text, new_text)
    if q in gitview.norm_ws("\n".join(added)):
        return True, ""
    # 幸存原文：这次提交在该位置确实删了文本，引文不在新增行里（是留下来的原文）。
    # 同一位置同时修多条 finding 时，「删 A + 替换 B」不能让 A 的纯删句结清失效。
    if deleted and q not in gitview.norm_ws("\n".join(added)):
        return True, ""
    if code_changed:
        return True, ""          # design 单元：修复在 os/ 代码里
    if not added and not deleted:
        # 纯移句：行集合不变、顺序变了；prompt 合同允许引用幸存原文。
        # 只差空白（含空格/换行）不算。
        if gitview.norm_ws(old_text) != gitview.norm_ws(new_text):
            return True, ""
        return False, "只改了空白"
    return False, "引文不是这次修复新增的（旧引文或只改了空白）"


def _p3_commit_ok(gv: gitview.GitView, doc: str, unit: table.Unit, commit: str,
                  ids: list[str], findings: dict[str, FindingState],
                  open_p3: set[str], units: dict[str, table.Unit]) -> bool:
    """P3 修复提交：不带 Refs；引用的每条都是「本区间开始时仍开放」的 P3，且该位置真的被改；
    单父、无二进制；改动行数不超过 6 × 条数。

    用 open_p3 而不是逐条读 state：同一条提交修多条 P3 时，前一条结清不能让后一条失效。"""
    if not ids or gv.parent_count(commit, head=commit) != 1:
        return False
    cache = getattr(gv, "_p3_ok_cache", None)
    if cache is None:
        cache = {}
        gv._p3_ok_cache = cache                       # type: ignore[attr-defined]
    ckey = (doc, unit.key, unit.path, unit.kind, unit.chapters,
            commit, tuple(ids), frozenset(open_p3))
    if ckey in cache:
        return cache[ckey]
    for x in ids:
        f = findings.get(x)
        if f is None or f.level != "P3" or x not in open_p3:
            cache[ckey] = False
            return False
        # P3 主张本身就是空格/缩进类时，纯空白变更就是正确修法。主张文本来自只读报告，
        # 主对话伪造不了；阻断项走的 `_fix_commit` 不传 allow_ws，防御原样。
        if not (_location_changed(gv, doc, unit, commit, f.location, units,
                                  allow_ws=bool(_WS_CLAIM.search(f.claim)))
                or (unit.kind == "design" and _design_code_changed(gv, commit))):
            cache[ckey] = False
            return False
    add, dele, binary = gv.numstat3(commit, None)
    if binary:
        cache[ckey] = False
        return False
    ok = add + dele <= config.P3_FIX_MAX_LINES * len(ids)
    cache[ckey] = ok
    return ok


def _done_at(gv: gitview.GitView, doc: str, key: str, rev: str) -> bool:
    """该单元在 rev 时刻有可读且指向其祖先的完成记录。"""
    text = gv.show(rev, config.done_path(doc, key))
    if not text:
        return False
    try:
        rec = json.loads(text)
    except json.JSONDecodeError:
        return False
    if not isinstance(rec, dict) or rec.get("unit") != key:
        return False
    commit = str(rec.get("commit") or "")
    return bool(_SHA40.fullmatch(commit)) and gv.is_ancestor(commit, rev, head=rev)


def _seam_findings_at(gv: gitview.GitView, doc: str, units: dict[str, table.Unit],
                      rev: str) -> dict[str, str] | None:
    """从 rev 时刻的 seam 证据报告算出真实 finding id → location；无完整轮返回 None。"""
    seam = units.get("seam")
    if seam is None:
        return None
    cache = getattr(gv, "_seam_findings_cache", None)
    if cache is None:
        cache = {}
        gv._seam_findings_cache = cache               # type: ignore[attr-defined]
    ckey = (doc, rev)
    if ckey in cache:
        return cache[ckey]
    roles = {r.name for r in seam.roles}
    base = config.evidence_dir(doc, "seam")
    by_round: dict[int, dict[str, report.Report]] = {}
    for path in gv.list_files(rev, base):
        if not path.startswith(base + "/"):
            continue
        m = _REPORT_NAME.match(path.rsplit("/", 1)[-1])
        if not m:
            continue
        n, role = int(m.group(1)), m.group(2)
        if role not in roles:
            continue
        text = gv.show(rev, path) or ""
        rep, perrs = report.parse_partial(text)
        if perrs:
            continue
        by_round.setdefault(n, {})[role] = rep
    complete = [n for n, rs in by_round.items() if set(rs) == roles]
    if not complete:
        cache[ckey] = None
        return None
    out: dict[str, str] = {}
    for n in complete:
        for role, rep in by_round[n].items():
            for fnd in rep.findings:
                fid = report.finding_id(doc, "seam", n, role, fnd.location,
                                        fnd.claim, fnd.level)
                out[fid] = fnd.location
    cache[ckey] = out
    return out


def seam_repair_ok(gv: gitview.GitView, doc: str, commit: str,
                   units: dict[str, table.Unit]) -> bool:
    """作者确认的 seam 跨章一致性修复提交。

    契约（最小范围）：单父提交只改 seam 单元路径；带 `Seam-Repair: F-…` 与
    `Refs: F-…`，引用的 id 全是父提交已有 seam 报告里的真实 finding，且提交
    真的改了这些 finding 的位置；父提交上 seam 的全部输入已 done、seam 已有
    至少一轮完整评审。普通提交、改代码/设计/证据的提交、无真实 finding 的
    提交都不算，仍按原规则重开。
    """
    seam = units.get("seam")
    if seam is None:
        return False
    cache = getattr(gv, "_seam_repair_cache", None)
    if cache is None:
        cache = {}
        gv._seam_repair_cache = cache
    key = (doc, commit, seam.path, tuple(seam.inputs),
           tuple(r.name for r in seam.roles))
    if key in cache:
        return cache[key]
    ok = False
    parent = gv.parent(commit) if gv.parent_count(commit) == 1 else None
    paths = gv.changed_paths(commit) if parent else []
    if parent and paths and all(p == seam.path for p in paths):
        tr = gitview.trailers(gv.message(commit))
        ids = tr.get("Seam-Repair", [])
        refs = tr.get("Refs", [])
        if ids and refs and set(ids) <= set(refs):
            if all(_done_at(gv, doc, ik, parent) for ik in seam.inputs):
                findings = _seam_findings_at(gv, doc, units, parent)
                if findings is not None and all(
                        fid in findings and _location_changed(
                            gv, doc, seam, commit, findings[fid], units)
                        for fid in set(ids) | set(refs)):
                    ok = True
    cache[key] = ok
    return ok


def effective_content_sig(gv: gitview.GitView, doc: str, unit: table.Unit,
                          rev: str, units: dict[str, table.Unit]) -> str:
    """忽略合法 seam-repair 提交的单元内容指纹。

    只有正文文档单元受影响：从 rev 往回跳过尾部连续的合法 seam-repair 提交，
    返回其之前的内容指纹，使已完成的上游单元与下游绑定保持稳定。seam 单元
    本身、非正文路径、以及尾部出现普通内容改动的历史都返回真实指纹（fail-closed）。
    """
    actual = artifact.content_sig(gv, unit, rev)
    seam = units.get("seam")
    if unit.key == "seam" or seam is None or unit.path != seam.path or unit.kind != "doc":
        return actual
    cache = getattr(gv, "_effective_sig_cache", None)
    if cache is None:
        cache = {}
        gv._effective_sig_cache = cache
    key = (doc, unit.key, rev, unit.path, tuple(sorted(units)))
    if key in cache:
        return cache[key]
    base = rev
    saw_repair = False
    for c in gv.path_commits(rev, unit.path):
        parent = gv.parent(c)
        if not parent:
            break
        if artifact.content_sig(gv, unit, c) == artifact.content_sig(gv, unit, parent):
            continue
        if seam_repair_ok(gv, doc, c, units):
            saw_repair = True
            base = parent
            continue
        break
    sig = artifact.content_sig(gv, unit, base) if saw_repair else actual
    cache[key] = sig
    return sig


def upstream_sigs(gv: gitview.GitView, doc: str, unit: table.Unit,
                  rev: str, units: dict[str, table.Unit]) -> dict[str, str]:
    """单元输入的内容指纹；正文输入用 seam-repair 稳定的 effective 指纹。"""
    return {ik: effective_content_sig(gv, doc, units[ik], rev, units)
            for ik in unit.inputs if ik in units}


def substantive(gv: gitview.GitView, doc: str, unit: table.Unit, a: str, b: str,
                findings: dict[str, FindingState], open_p3: set[str],
                author_edits: set[str], units: dict[str, table.Unit]) -> bool:
    """(a, b] 里有没有「实质改动」：改了单元内容，且不是合格 P3 提交或作者登记的编辑。

    判定分两层：
      1. 逐提交看：单父提交若改了内容、又不是合格 P3 提交/作者编辑，就是实质改动。
      2. merge 兜底：**所有**出现在区间里的 merge 提交都按实质改动处理——evil merge
         可以塞进没人审过的正文，而它的 parent_count > 1 会被逐提交循环跳过
         （对抗评审 reproducer：一个合法 P3 提交 + 一个 evil merge，counter 保持 2）。
         这条不能靠端点比较实现：端点比较会把「合法的 P3 修改」也算成变动。
    """
    if a == b or not b:
        return False
    commits = gv.commits_between(a, b, head=b)
    if len(commits) > 1:
        gv.prefetch_changed_paths(commits)
    is_design = unit.kind == "design"
    saw_change = False
    for c in commits:
        paths = gv.changed_paths(c)
        if is_design:
            may_touch = (unit.path in paths
                         or any(p == "os" or p.startswith("os/") for p in paths))
        else:
            may_touch = unit.path in paths
        if gv.parent_count(c, head=b) > 1:
            if not may_touch:
                continue
            # merge：内容由它带进来的提交负责，但 merge 本身可以是 evil merge。
            # 只要这次 merge 与它的第二个父提交内容不同，就按实质改动处理。
            parents = gv.parents(c, head=b)
            base = parents[1] if len(parents) > 1 else (parents[0] if parents else "")
            if base and artifact.content_sig(gv, unit, c) != artifact.content_sig(gv, unit, base):
                return True
            continue
        if not may_touch:
            continue
        parent = gv.parent(c, head=b)
        if artifact.content_sig(gv, unit, c) == artifact.content_sig(gv, unit, parent or ""):
            continue
        saw_change = True
        if unit.key != "seam" and seam_repair_ok(gv, doc, c, units):
            continue
        if c in author_edits:
            continue
        tr = gitview.trailers(gv.message(c, head=b))
        if tr.get("P3") and not tr.get("Refs") and _p3_commit_ok(
                gv, doc, unit, c, tr["P3"], findings, open_p3, units):
            continue
        return True
    if not saw_change and artifact.content_sig(gv, unit, a) != artifact.content_sig(gv, unit, b):
        return True          # 端点不同却没有提交解释：按实质改动处理（fail-closed）
    return False


class _RoundRef:
    """rewritten_rounds 只需要 doc/unit 两个字段；UnitState 构造在它之后。"""

    def __init__(self, doc: str, unit: str):
        self.doc, self.unit = doc, unit


# reflog 的 %gs 带 "commit: " / "commit (amend): " 前缀；直接 startswith 会永远不命中
_REVIEW_SUBJECT = re.compile(r"^(?:commit(?: \(amend\))?: )?wf5\(review\):\s*(.*)$")


def _review_tail(subject: str) -> str | None:
    """从 subject（可能带 reflog 的 `commit: ` 前缀）里取轮次标识。"""
    m = _REVIEW_SUBJECT.match((subject or "").strip())
    return m.group(1).strip() if m else None


def _round_index(gv: gitview.GitView) -> dict[tuple[str, str, str], list[str]]:
    """(篇, 单元, 轮次号) → 提交表。

    一次 `git log --all --format=%H%x09%s --grep=` 拿全库的轮提交，按 HEAD 缓存。
    旧实现对每个单元遍历全部提交、逐个 `git log -1` 取 subject：13 单元 × 数千提交，
    整套测试从 2 分钟涨到 8 分钟。"""
    head = gv.head()
    cache = getattr(gv, "_round_index", None)
    if cache is None:
        cache = {}
        gv._round_index = cache                             # type: ignore[attr-defined]
    if cache.get("head") == head:
        return cache["idx"]
    idx: dict[tuple[str, str, str], list[str]] = {}
    r = subprocess.run(["git", "log", "--all", "--format=%H%x09%s", "--fixed-strings",
                        "--grep=wf5(review):"], cwd=gv.root, capture_output=True, text=True)
    for line in r.stdout.splitlines():
        sha, _, subject = line.partition("\t")
        tail = _review_tail(subject)
        if not sha or tail is None:
            continue
        parts = tail.split()
        if len(parts) < 3:
            continue
        idx.setdefault((parts[0], parts[1], parts[-1]), []).append(sha)
    # reflog 里被丢弃的轮：它们不在 --all 里，%gs 也不会写轮提交的说明。
    # 唯一能拿到的是 reflog 条目的 sha 本身：凡是不在 HEAD 历史里的 reflog 条目，
    # 如果它本身是一个 `wf5(review):` 提交，就按被丢弃的轮记录；如果是 `reset:
    # moving to <sha>` 这类动作，把它记录的 <sha> 也收进来（那个 sha 之后可能
    # 被重做成同名轮）。
    known = set(gv.commits_between("", "HEAD"))
    seen_shas: set[str] = set()
    for ref in ("HEAD", "ORIG_HEAD"):
        rr = subprocess.run(["git", "reflog", "--format=%H%x09%gs", ref], cwd=gv.root,
                            capture_output=True, text=True)
        for line in rr.stdout.splitlines():
            sha, _, subject = line.partition("\t")
            if not sha or sha in known or sha in seen_shas:
                continue
            seen_shas.add(sha)
            tail = _review_tail(subject)
            if tail is not None:
                parts = tail.split()
                if len(parts) >= 3:
                    lst = idx.setdefault((parts[0], parts[1], parts[-1]), [])
                    if sha not in lst:
                        lst.append(sha)
                continue
            # reset/rebase 之类动作：把 subject 里出现的 sha 收进来
            for cand in re.findall(r"[0-9a-f]{7,40}", subject):
                full = subprocess.run(["git", "rev-parse", "--verify", "--quiet",
                                       cand + "^{commit}"], cwd=gv.root,
                                      capture_output=True, text=True)
                fullsha = full.stdout.strip()
                if not fullsha or fullsha in known or fullsha in seen_shas:
                    continue
                seen_shas.add(fullsha)
                sub = subprocess.run(["git", "log", "-1", "--format=%s", fullsha],
                                     cwd=gv.root, capture_output=True, text=True).stdout.strip()
                t2 = _review_tail(sub)
                if t2 is not None:
                    parts = t2.split()
                    if len(parts) >= 3:
                        lst = idx.setdefault((parts[0], parts[1], parts[-1]), [])
                        if fullsha not in lst:
                            lst.append(fullsha)
    cache["head"], cache["idx"] = head, idx
    return idx


def rewritten_rounds(gv: gitview.GitView, st) -> list[str]:
    """被丢弃/改写的**轮次号**。

    只拦「把已入库的轮换掉」，不拦正常重试：
      · 同一 (篇, 单元, 轮次号) 出现两次且提交不同 —— 被 amend 换过；
      · 不在当前历史里的 `wf5(review):` 提交（reflog / 其他分支）与可达历史中的
        同名轮碰撞 —— 被 reset 丢掉后重做了。
    正常流程里失败的一轮（评审者没产出合格报告）**不会**写 `wf5(review)`，
    所以「重跑同一轮」不会误报。
    """
    idx = _round_index(gv)
    reachable = set(gv.commits_between("", "HEAD"))
    out: list[str] = []
    for (doc, unit, rid), shas in idx.items():
        if doc != st.doc or unit != st.unit:
            continue
        uniq = sorted(set(shas))
        live = [c for c in uniq if c in reachable]
        dead = [c for c in uniq if c not in reachable]
        if not dead or not live:
            continue
        # 一轮里评审者的「纠错重写」是正常的：同一轮次的提交会在列出来之前被 amend
        # 或重启（sim 的假评审者就这么做）。真正要拦的是「已经入库的一轮被换掉」。
        # 判据：被丢弃的那个提交里**报告与 plan 都已入库**（这才是「入库轮」），
        # 而它现在已经不可达。
        def archived(c: str) -> bool:
            try:
                files = gv.list_files(c, config.evidence_dir(st.doc, st.unit))
            except gitview.GitError:
                return False
            names = {x.rsplit("/", 1)[-1] for x in files}
            return (any(n.startswith(f"r{rid_n}") for n in names)
                    and f"r{rid_n}.plan.json" in names)
        m = re.match(r"r(\d{2,3})", rid)
        rid_n = m.group(1) if m else ""
        if not rid_n:
            continue
        if any(archived(c) for c in dead):
            out.append(rid)
    return sorted(out)


def _location_retired(gv: gitview.GitView, doc: str, unit: table.Unit,
                      a: str, b: str, location: str,
                      units: dict[str, table.Unit]) -> bool:
    """该位置在 a 的**本单元**里存在、在 b 里不存在（标题被改名或小节被删）。

    只看本单元：上游单元的同号位置不算（`test_deleted_local_location_is_not_fixed_by_upstream`
    就是这条边界）。
    """
    cache = getattr(gv, "_loc_retired_cache", None)
    if cache is None:
        cache = {}
        gv._loc_retired_cache = cache                  # type: ignore[attr-defined]
    gran = _granularity_for_location(location)
    ckey = (doc, unit.key, unit.path, unit.kind, unit.chapters, a, b, location, gran)
    if ckey in cache:
        return cache[ckey]

    def own_has(rev: str) -> bool:
        art = artifact.at(gv, doc, unit, rev, gran)
        if art is None:
            return False
        return (next((p for p in art.positions if p.id == location), None)
                is not None) or art.entries.get(location) is not None

    res = own_has(a) and not own_has(b)
    cache[ckey] = res
    return res


def _fix_commit(gv: gitview.GitView, doc: str, unit: table.Unit, fid: str,
                location: str, after: str, up_to: str,
                units: dict[str, table.Unit], claim: str | None = None) -> str:
    if not after:
        return ""
    for c in gv.commits_between(after, up_to, head=up_to):
        if gv.parent_count(c, head=up_to) != 1:
            continue
        if fid not in gitview.trailers(gv.message(c, head=up_to)).get("Refs", []):
            continue
        if (_location_changed(gv, doc, unit, c, location, units)
                or (unit.kind == "design" and _design_code_changed(gv, c))
                or (claim is not None and _RENAME_CLAIM.search(claim)
                    and _location_retired(gv, doc, unit, after, c, location, units))):
            return c
    return ""


def _p3_fix_commit(gv: gitview.GitView, doc: str, unit: table.Unit, fid: str,
                   after: str, up_to: str, findings: dict[str, FindingState],
                   open_p3: set[str], units: dict[str, table.Unit]) -> str:
    if not after:
        return ""
    for c in gv.commits_between(after, up_to, head=up_to):
        tr = gitview.trailers(gv.message(c, head=up_to))
        if fid not in tr.get("P3", []):
            continue
        if _p3_commit_ok(gv, doc, unit, c, tr["P3"], findings, open_p3, units):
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


def _author_targets(findings: dict[str, FindingState]) -> list[str]:
    """需要作者出手的目标（具体的 finding 编号，作者豁免命令才能作用在上面）：
    同一 finding 三次仍成立，或同一位置三个不同轮次都报阻断（列出该位置所有未结的阻断项）。"""
    # 只看仍成立的（`open`）。`fixed` 是「已修、等提出者确认」，由
    # `confirm_fixed` 轮处理；把它算进这里会让一条修好的 finding 把单元
    # 判成 needs_author，而 round 本来就能推进（D01 的 F-cbb008bef456 实测）。
    targets: set[str] = set()
    groups: dict[tuple[str, str], list[FindingState]] = {}
    for f in findings.values():
        if f.state != "open" or not f.blocking:
            continue
        if f.open_rounds >= config.OPEN_MAX:
            targets.add(f.id)
        groups.setdefault((f.by, f.location), []).append(f)
    for _key, fs in groups.items():
        if len({f.first_round for f in fs}) >= config.OPEN_MAX:
            targets |= {f.id for f in fs}
    return sorted(targets)


def simulate(gv: gitview.GitView, doc: str, unit: table.Unit, rounds: list[RoundInfo],
             author: list[dict], rules_now: str, upstream_now: dict[str, str],
             head: str, units: dict[str, table.Unit],
             record_meta: bool = True) -> tuple[dict[str, FindingState], int, list[str]]:
    errors: list[str] = []
    findings: dict[str, FindingState] = {}
    author_edits = {r["commit"] for r in author if r.get("act") == "edit"}
    waives = [r for r in author if r.get("act") in ("waive", "waive-editorial")]
    waived_ids = {str(w.get("finding", "")) for w in waives}
    waives_by_fid: dict[str, list[dict]] = {}
    for w in waives:
        fid = str(w.get("finding", ""))
        if fid:
            waives_by_fid.setdefault(fid, []).append(w)
    resolvers: dict[str, artifact.Resolver] = {}

    def resolver(rev: str, gran: str = "coarse") -> artifact.Resolver:
        key = (rev, gran)
        if key not in resolvers:
            resolvers[key] = _resolver(gv, doc, unit, rev, units, gran)
        return resolvers[key]

    def apply_waives(rev: str) -> None:
        for f in findings.values():
            if f.state == "closed":
                continue
            ws = waives_by_fid.get(f.id)
            if not ws:
                continue
            for w in ws:
                if gv.is_ancestor(w.get("commit", ""), rev, head=head):
                    f.state, f.closed_by = "closed", "waive"
                    break

    def canon_of(loc) -> str:
        return loc[2].id if loc[0] == unit.key else f"{loc[0]}:{loc[2].id}"

    counter = 0
    final_change = False
    for idx, r in enumerate(rounds):
        line_invalid: list[str] = []
        # 先用「上一轮结束时的状态」判这一轮之前的区间有没有实质改动；
        # 下面的 commit 结清会改状态（P3 变 closed），不能拿改后的状态重判。
        open_p3 = {f.id for f in findings.values()
                   if f.level == "P3" and f.state == "open"}
        pre_substantive = bool(idx > 0 and substantive(
            gv, doc, unit, rounds[idx - 1].commit, r.commit, findings, open_p3,
            author_edits, units))
        apply_waives(r.commit)
        # 轮开始前的 commit 状态：阻断项 fixed、P3 已由提交结清
        for f in findings.values():
            if f.state != "open":
                continue
            if f.blocking:
                fc = _fix_commit(gv, doc, unit, f.id, f.location, f.last_open_commit,
                                 r.commit, units, claim=f.claim)
                if fc:
                    f.state, f.fix_commit = "fixed", fc
            else:
                pc = _p3_fix_commit(gv, doc, unit, f.id, f.last_open_commit, r.commit,
                                    findings, open_p3, units)
                if pc:
                    f.state, f.closed_by, f.closed_round = "closed", "p3", r.n
        # 新 finding：位置先归一到真实位置（上游位置保留单元前缀）
        fine_r = r.granularity == "fine"
        _res_r = resolver(r.commit, r.granularity)
        own_ids_r = [p.id for p in _res_r.own.positions] if _res_r.own else []
        new_blocking = new_p3 = 0
        for role, rep in r.reports.items():
            res_new = resolver(r.commit, r.granularity)
            for fnd in rep.findings:
                fid = report.finding_id(doc, unit.key, r.n, role, fnd.location, fnd.claim,
                                        fnd.level)
                if fid in findings:
                    continue
                loc = res_new.resolve(fnd.location)
                if loc is None:
                    line_invalid.append(
                        f"{role}: finding 的位置 {fnd.location} 不是本单元或上游的真实位置")
                    continue
                fs = FindingState(fid, fnd.level, canon_of(loc), fnd.claim, fnd.fix,
                                  list(fnd.basis), role, r.n)
                _new_finding(fs, r)
                findings[fid] = fs
                new_blocking += 1 if fnd.level in BLOCKING else 0
                new_p3 += 1 if fnd.level == "P3" else 0
        opened_this_round: set[str] = set()
        opened_locs: set[str] = set()
        for role, rep in r.reports.items():
            res = resolver(r.commit, r.granularity)
            for v in rep.verdicts:
                if fine_r and v.verdict == "OK":
                    exp_locs = positions.expand_ok_locations(v.location, own_ids_r)
                    if exp_locs is not None:
                        for e_pid in exp_locs:
                            e_loc = res.resolve(e_pid)
                            if e_loc is None:
                                continue
                            e_canon = canon_of(e_loc)
                            if unit.inputs and not v.cites:
                                line_invalid.append(
                                    f"{role}: {e_canon} 的 OK 没有写它对照了哪些上游条目")
                            e_mine = [f.id for f in findings.values()
                                      if f.by == role and f.location == e_canon and f.blocking
                                      and f.state != "closed" and f.first_round <= r.n]
                            if e_mine:
                                line_invalid.append(
                                    f"{role}: {e_canon} 的 OK 不作数（你在该位置有未决的阻断 finding："
                                    + ", ".join(e_mine) + "）")
                        continue
                loc = res.resolve(v.location)
                if loc is None:
                    line_invalid.append(f"{role}: 位置 {v.location} 不是本单元或上游的真实位置")
                    continue
                loc_art, loc_pos = loc[1], loc[2]
                canon = canon_of(loc)
                if v.verdict == "OK":
                    if unit.inputs and not v.cites:
                        line_invalid.append(
                            f"{role}: {canon} 的 OK 没有写它对照了哪些上游条目")
                    mine = [f.id for f in findings.values()
                            if f.by == role and f.location == canon and f.blocking
                            and f.state != "closed" and f.first_round <= r.n]
                    if mine:
                        line_invalid.append(
                            f"{role}: {canon} 的 OK 不作数（你在该位置有未决的阻断 finding："
                            + ", ".join(mine) + "）")
                    continue
                if v.verdict == "OPEN":
                    opened_locs.add(canon)
                if v.verdict == "OPEN" and not v.finding_id:
                    same = [f for f in findings.values()
                            if f.by == role and f.location == canon and f.first_round == r.n]
                    if same:
                        continue
                    cands = [f for f in findings.values()
                             if f.by == role and f.location == canon and f.blocking
                             and f.state in ("open", "fixed")]
                    if len(cands) == 1:
                        f = cands[0]
                        f.state = "open"
                        f.last_open_round = r.n
                        f.last_open_commit = r.commit
                        if f.id not in opened_this_round:
                            opened_this_round.add(f.id)
                            f.open_rounds += 1
                        continue
                    line_invalid.append(
                        f"{role}: {canon} 的 OPEN 没有对应的 finding（问题必须写成 finding 行，"
                        "或引用唯一一条未结 finding 的 id）")
                    continue
                fid = v.finding_id
                f = findings.get(fid)
                if f is None:
                    line_invalid.append(f"{role}: {v.verdict} 引用的 {fid} 不存在")
                    continue
                if f.by != role:
                    line_invalid.append(f"{role}: {v.verdict} 只能由提出者（{f.by}）做出")
                    continue
                retired = _location_retired(
                    gv, doc, unit, f.last_open_commit, r.commit, f.location, units)
                if canon != f.location and not retired:
                    line_invalid.append(
                        f"{role}: {v.verdict} 的位置 {canon} 与 finding 的位置 {f.location} 不一致")
                    continue
                if retired and loc[0] != unit.key:
                    line_invalid.append(
                        f"{role}: {v.verdict} 的位置 {canon} 不在本单元（{unit.key}）内")
                    continue
                if v.verdict == "RESOLVED":
                    if not f.blocking:
                        line_invalid.append(f"{role}: {fid} 是 P3，由 `P3:` 提交结清，不要写 RESOLVED")
                        continue
                    if f.first_round >= r.n:
                        line_invalid.append(
                            f"{role}: {fid} 不能在同一轮里结清自己刚报的 finding")
                        continue
                    fc = _fix_commit(gv, doc, unit, fid, f.location, f.last_open_commit,
                                     r.commit, units, claim=f.claim)
                    if not fc:
                        line_invalid.append(
                            f"{role}: {fid} 还没有真正改动该位置的 `Refs: {fid}` 提交，"
                            "RESOLVED 不作数")
                        continue
                    if not artifact.quote_ok(loc_art, loc_pos, v.quote):
                        line_invalid.append(
                            f"{role}: {fid} 的 RESOLVED 引文不在 {canon} 的当前文本里，"
                            "或不唯一（至少 8 个非空白字符）")
                        continue
                    # 位置退役后没有「同位置前后文本」可比：fix_commit 已确认
                    # 真实改过；引文只需出现在当前（新）位置里。
                    qn, why_q = (True, "") if retired else quote_new(
                        gv, doc, unit, f.location,
                        f.last_open_commit, r.commit, v.quote, units)
                    if not qn:
                        line_invalid.append(f"{role}: {fid} 的 RESOLVED 不算数：{why_q}")
                        continue
                    f.state, f.closed_by, f.closed_round, f.fix_commit = "closed", "resolved", r.n, fc
                    continue
                # OPEN：维持
                if f.first_round >= r.n:
                    continue          # 同一轮报出的 finding：位置用 OPEN 标出，正常，不重复计数
                if f.state == "closed":
                    line_invalid.append(
                        f"{role}: {fid} 已经结清，不要再写 OPEN；新问题写一条新 finding")
                    continue
                f.state = "open"
                f.last_open_round = r.n
                f.last_open_commit = r.commit
                if fid not in opened_this_round:
                    opened_this_round.add(fid)
                    f.open_rounds += 1
        # 新报的阻断项必须有 OPEN 行（旧引擎的质量判据）
        new_block_canon = {}
        for role, rep in r.reports.items():
            res_new2 = resolver(r.commit, r.granularity)
            for fnd in rep.findings:
                if fnd.level not in BLOCKING:
                    continue
                loc2 = res_new2.resolve(fnd.location)
                if loc2 is not None:
                    new_block_canon[fnd.claim] = canon_of(loc2)
        missing_open = sorted({canon for claim, canon in new_block_canon.items()
                               if canon not in opened_locs})
        if missing_open:
            line_invalid.append("有阻断级 finding 却没有 OPEN 行的位置："
                                + ", ".join(missing_open))
        # 位置覆盖（只要求本单元自己的位置）：入库硬门始终 100% 逐位置给 verdict；
        # 细粒度轮同样展开 OK 区间写法后核对覆盖，漏位置一律计入 line_invalid。
        for role, rep in r.reports.items():
            res = resolver(r.commit, r.granularity)
            if res.own is None:
                continue
            cov: set[str] = set()
            for v in rep.verdicts:
                if fine_r and v.verdict == "OK":
                    exp_locs = positions.expand_ok_locations(v.location, own_ids_r)
                    if exp_locs is not None:
                        cov.update(exp_locs)
                        continue
                loc = res.resolve(v.location)
                if loc is None or loc[0] != unit.key:
                    continue
                cov.add(loc[2].id)
            missing = [p.id for p in res.own.positions if p.id not in cov]
            if missing:
                line_invalid.append(f"{role}: 缺 verdict 的位置：" + ", ".join(missing))
        blocking_after = (any(f.state in ("open", "fixed") and f.blocking
                              and f.id not in waived_ids
                              for f in findings.values())
                          or bool(line_invalid))
        rules_ok = all(h.get("rules") == rules_now for h in r.headers.values())
        upstream_ok = all(h.get("upstream") == upstream_now for h in r.headers.values())
        if pre_substantive:
            counter = 0
        if not (rules_ok and upstream_ok):
            counter = 0
        elif blocking_after:
            counter = 0
        else:
            counter += 1
        r.clean_rounds = counter
        if record_meta:
            r.line_invalid = line_invalid
            r.blocking_count = new_blocking
            r.p3_count = new_p3
            r.blocking_after = blocking_after
            r.rules_ok = rules_ok
            r.upstream_ok = upstream_ok
    # 以 HEAD 为准更新一次：最后一轮之后的变化。
    # 先算「最后一轮之后有没有实质改动」——这一步要用轮末的状态（P3 还没被下面的
    # commit 结清），否则已闭的 P3 会让合格提交被当成实质改动。
    final_open_p3 = {f.id for f in findings.values()
                     if f.level == "P3" and f.state == "open"}
    final_change = bool(rounds and substantive(gv, doc, unit, rounds[-1].commit, head,
                                               findings, final_open_p3, author_edits, units))
    apply_waives(head)
    for f in findings.values():
        if f.state == "open" and f.blocking:
            fc = _fix_commit(gv, doc, unit, f.id, f.location, f.last_open_commit, head,
                             units, claim=f.claim)
            if fc:
                f.state, f.fix_commit = "fixed", fc
        elif f.state == "open" and not f.blocking:
            pc = _p3_fix_commit(gv, doc, unit, f.id, f.last_open_commit, head, findings,
                                final_open_p3, units)
            if pc:
                f.state, f.closed_by = "closed", "p3"
    if final_change:
        counter = 0
    return findings, counter, errors, final_change


# ---------------------------------------------------------------------------
# 门
# ---------------------------------------------------------------------------
def gate_binding(gv: gitview.GitView, doc: str, unit: table.Unit, rules: str,
                 units: dict[str, table.Unit], head: str,
                 tool_rev: str | None = None) -> dict:
    """门的绑定：内容指纹、上游指纹、规则指纹、门工具自身的哈希。

    `tool_rev` 给定时按该提交里的门工具内容算哈希（核验旧门记录用），否则读工作区。"""
    binding: dict[str, str] = {
        "content": effective_content_sig(gv, doc, unit, head, units),
        "rules": rules,
    }
    for ik in unit.inputs:
        iu = units.get(ik)
        if iu is not None:
            binding[f"input:{ik}"] = effective_content_sig(gv, doc, iu, head, units)
    if unit.kind == "design":
        binding["os@HEAD"] = gv.tree_id(head, "os")
        binding["doc_code_ref"] = gv.blob(head, "rewrite-notes/meta/db/doc_code_ref.csv") or ""
        try:
            from . import regress_gate
            for sf in regress_gate.scope_files(unit.path):
                binding[sf] = gv.blob(head, sf) or ""
        except Exception:
            pass
    for g in unit.gates:
        if g.internal:
            binding[f"gate:{g.name}"] = "internal"
        elif len(g.argv) > 1:
            blob = gv.show(tool_rev, g.argv[1]) if tool_rev else None
            if blob is not None:
                binding[f"gate:{g.name}"] = hashlib.sha256(blob.encode("utf-8")).hexdigest()
            else:
                tool = gv.root / g.argv[1]
                if tool.is_file():
                    binding[f"gate:{g.name}"] = hashlib.sha256(tool.read_bytes()).hexdigest()
    return binding


def gate_state(gv: gitview.GitView, doc: str, unit: table.Unit, rules: str,
               units: dict[str, table.Unit], head: str,
               tool_rev: str | None = None,
               names: list[str] | None = None) -> tuple[bool, list[str], list[str]]:
    """(全绿, 缺的门, 失败的门)。同一 binding 取最新记录；`names` 只查这些门。

    门记录和报告一样是证据：必须由单个提交引入且之后没被改过（改 rc=1→0 是最直接的
    假完成路径）。格式不合法（不是对象、类型不对）按「这道门没有合格记录」处理，
    不能让 status 崩。"""
    head = gv._sha(head)
    wanted = list(names) if names is not None else [g.name for g in unit.gates]
    cache = getattr(gv, "_gate_state_cache", None)
    if cache is None:
        cache = {}
        gv._gate_state_cache = cache                  # type: ignore[attr-defined]
    ckey = (doc, unit.key, unit.path, tuple(g.name for g in unit.gates),
            rules, head, tool_rev, tuple(wanted))
    if ckey in cache:
        _ok, _m, _f = cache[ckey]
        return _ok, list(_m), list(_f)
    wanted_set = set(wanted)
    binding = gate_binding(gv, doc, unit, rules, units, head, tool_rev)
    base = config.gate_dir(doc, unit.key)
    files = [p for p in gv.list_files(head, base) if p.startswith(base + "/")]
    cand_files = [p for p in files
                  if not ("@" in p.rsplit("/", 1)[-1]
                          and p.rsplit("/", 1)[-1].split("@", 1)[0] not in wanted_set)]
    if cand_files:
        gv.prefetch_blobs([(head, p) for p in cand_files])
    recs: dict[str, list[dict]] = {}
    for path in cand_files:
        text = gv.show(head, path)
        if not text:
            continue
        try:
            rec = json.loads(text)
        except json.JSONDecodeError:
            continue
        if not isinstance(rec, dict):
            continue
        name = rec.get("gate")
        if not isinstance(name, str) or not name or name not in wanted_set:
            continue
        # 只有 binding 与当前一致的记录才会被采用；先过滤再做 immutable 校验
        # （校验结果只影响被采用的记录，语义不变）。
        if rec.get("binding") != binding:
            continue
        if not isinstance(rec.get("rc"), int):
            continue
        if not _gate_record_immutable(gv, path, head):
            continue
        recs.setdefault(name, []).append(rec)
    missing: list[str] = []
    failed: list[str] = []
    for name in wanted:
        mine = recs.get(name, [])
        if not mine:
            missing.append(name)
            continue
        latest = max(mine, key=lambda r: (int(r.get("at_ns") or 0), str(r.get("at", ""))))
        if latest.get("rc") != 0:
            failed.append(name)
    res = ((not missing and not failed), missing, failed)
    cache[ckey] = res
    return res[0], list(res[1]), list(res[2])


def _gate_record_immutable(gv: gitview.GitView, path: str, head: str) -> bool:
    """门记录只有一种合法历史：由一个提交引入，之后内容不变。

    还要**记录里的 `commit` 就是引入它的那个提交**：`git commit --amend` 会把
    引入提交整个换掉，`added_commits` 只看到新 sha，光看「blob 没变」拦不住
    「改 rc=1→0 再 amend」（对抗评审 reproducer）。绑定 `commit` 之后，
    amend 出来的记录与它自报的 commit 对不上，按「没有合格记录」处理。
    """
    adds = gv.added_commits(path, head=head)
    if len(adds) != 1:
        return False
    if not gv.blob_matches_add(path, adds[0], head):
        return False
    text = gv.show(head, path) or ""
    try:
        rec = json.loads(text)
    except json.JSONDecodeError:
        return False
    if not isinstance(rec, dict):
        return False
    added_parent = gv.parent(adds[0], head=head) or ""
    recorded = str(rec.get("commit") or "")
    if not _SHA40.fullmatch(recorded):
        return False
    if not (added_parent == recorded or adds[0] == recorded):
        return False
    # `commit --amend` 只改内容、父提交不变，所以父关系拦不住它。直接查 reflog：
    # 引入提交被 amend 过，就说明记录可能被改过（引擎写记录后只用普通 commit）。
    return adds[0] not in gv.amended_commits()


# ---------------------------------------------------------------------------
# 一个单元的状态
# ---------------------------------------------------------------------------
def _code_delta(gv: gitview.GitView, doc: str, unit: table.Unit,
                rounds: list[RoundInfo], head: str) -> dict:
    """code 单元自本篇首轮以来 os/ 的改动量（只读护栏，不进状态机；零改动不等
    于假完成，但要让作者一眼看到）。只看单父提交，跳过 merge。"""
    start = rounds[0].commit if rounds else ""
    if not start:
        return {"files": 0, "added": 0, "deleted": 0, "since": ""}
    out = gv.git("log", "--no-merges", "--format=tformat:COMMIT%x09%H",
                 "--numstat", f"{start}..{head}", "--", "os/", check=False)
    files: set[str] = set()
    added = deleted = 0
    cur_files: list[str] = []
    cur_add = cur_del = 0
    cur_bin = False
    in_commit = False

    def _flush() -> None:
        nonlocal added, deleted
        if in_commit and cur_files and not cur_bin:
            files.update(cur_files)
            added += cur_add
            deleted += cur_del

    for line in out.splitlines():
        if line.startswith("COMMIT\t"):
            _flush()
            cur_files, cur_add, cur_del, cur_bin = [], 0, 0, False
            in_commit = True
            continue
        if not in_commit:
            continue
        parts = line.split("\t")
        if len(parts) == 3:
            cur_files.append(parts[2])
            if parts[0] == "-" or parts[1] == "-":
                cur_bin = True
            else:
                cur_add += int(parts[0])
                cur_del += int(parts[1])
    _flush()
    return {"files": len(files), "added": added, "deleted": deleted,
            "since": start[:12] if start else ""}


def unit_state(doc: str, key: str, root: Path | None = None,
               gv: gitview.GitView | None = None,
               units: dict[str, table.Unit] | None = None,
               _memo: dict[str, "UnitState"] | None = None,
               include_code_delta: bool = True) -> UnitState:
    """一个单元的状态。

    `_memo` 是本次计算内的共享缓存：算下游时用它的上游结果，不再沿依赖递归重算。
    旧实现里 13 个单元要算 369 次 `unit_state`（全表 3 分 27 秒，实测），
    有了它整篇按单元数各算一次。参数带下划线是有意的：调用方不该传它。
    """
    root = Path(root) if root else config.root()
    gv = gv or gitview.GitView(root)
    if _memo is None:
        _memo = {}
    if key in _memo:
        return _memo[key]
    head = gv.head()
    with gv.at_head(head):
        return _unit_state_at_head(doc, key, root, gv, units, _memo,
                                   head, include_code_delta)


def _unit_state_at_head(doc: str, key: str, root: Path,
                        gv: gitview.GitView,
                        units: dict[str, table.Unit] | None,
                        _memo: dict[str, "UnitState"],
                        head: str,
                        include_code_delta: bool) -> UnitState:
    units = units if units is not None else table.units_for(doc)
    unit = units[key]
    rules = rules_hash(gv, head=head)
    rounds, errors, warnings = load_rounds(gv, doc, unit, head)
    author, aerrs = load_author(gv, doc, head)
    errors += aerrs
    upstream_now = upstream_sigs(gv, doc, unit, head, units)
    findings, counter, serrs, final_change = simulate(gv, doc, unit, rounds, author, rules,
                                                      upstream_now, head, units)
    errors += serrs
    ok, missing, failed = gate_state(gv, doc, unit, rules, units, head)
    up_states = {ik: unit_state(doc, ik, root, gv, units, _memo, include_code_delta=False)
                 for ik in unit.inputs if ik in units}
    for ik, ust in up_states.items():
        _memo.setdefault(ik, ust)
    upstream_ready = all(s.status == "done" for s in up_states.values())
    done_text = gv.show(head, config.done_path(doc, key))
    done_rec = None
    if done_text:
        try:
            done_rec = json.loads(done_text)
        except json.JSONDecodeError:
            errors.append("done.json 不是合法 JSON")
        else:
            if not isinstance(done_rec, dict):
                errors.append("done.json 不是 JSON 对象")
                done_rec = None
    # 被丢弃/改写的轮：`reset --hard` 丢掉一轮、`--amend` 改掉一轮，都会让计数器
    # 回到旧值或直接到 2（对抗评审 reproducer）。证据树只读拦不住动历史。
    # 这里按「证据损坏」处理：状态不可信，交作者裁决，不能静默按新历史算 done。
    rewritten = rewritten_rounds(gv, _RoundRef(doc, key))
    if rewritten:
        errors.append("这些轮次被丢弃后重做或被改写：" + ", ".join(rewritten[:5]))
    handoff = gv.show(head, config.handoff_path(doc, key)) is not None
    # 作者显式恢复（`wf5 unhandoff` 写的 resume 记录）之后，移交不再压过状态：
    # 轮数用尽这一类也一并解除（否则「轮数到 12」永远不可恢复，作者没有出路）。
    # 恢复记录留在 author.jsonl 里可追溯；证据一条都没删。
    resumed = any(r.get("act") == "resume" and str(r.get("unit") or key) == key
                  for r in author)
    if resumed:
        handoff = False
    author_edits = {r["commit"] for r in author if r.get("act") == "edit"}
    unit_gates = {g.name for g in unit.gates}

    status = "in_review"
    if errors:
        status = "evidence_broken"
    elif done_rec is not None:
        done_commit = str(done_rec.get("commit", ""))
        findings_ok = not any(f.state in ("open", "fixed") for f in findings.values())
        up_ok = (done_rec.get("upstream") or {}) == upstream_now
        rec_ok = (done_rec.get("unit") == key
                  and done_rec.get("rounds") == len(rounds)
                  and bool(done_rec.get("rules"))
                  and bool(_SHA40.fullmatch(done_commit)))
        gates_rec = done_rec.get("gates")
        if not isinstance(gates_rec, dict):
            gates_rec = {}
        done_rules = str(done_rec.get("rules") or "")
        rec_names = set(gates_rec)
        # 门核验：记录里的门集合必须**等于**当前单元表要求的门集合，且每个都跑绿。
        #
        # 不能让完成记录自报「哪套门要满足」：伪造者只写跑过的门、漏掉没跑的，
        # 就能判 done（实测：`gates={"fastpass":0}` 漏掉 `slowfail`，status=done）。
        # 完成记录是证据，不是授权。
        #
        # 代价：单元表在完成之后新增门，这个单元变成 changed_after_done
        # （next.code=gate_set_changed），而不是静默保持 done。规则本来就要求跑
        # 文档期间不得改表（table.py 头部），这条让违规可见而不是被吞掉。
        gates_ok = (rec_names == unit_gates
                    and all(v == 0 for v in gates_rec.values()))
        if gates_ok:
            gates_at_done, _gm, _gf = gate_state(
                gv, doc, unit, done_rules, units, done_commit,
                tool_rev=done_commit, names=sorted(rec_names))
            gates_ok = gates_at_done
        common_ok = (bool(done_commit) and gv.is_ancestor(done_commit, head)
                     and findings_ok and up_ok and rec_ok and gates_ok
                     and len(rounds) <= config.ROUNDS_MAX
                     and not substantive(
                         gv, doc, unit, done_commit, head, findings,
                         {f.id for f in findings.values()
                          if f.level == "P3" and f.state == "open"},
                         author_edits, units))
        # 完成时的计数器要用「完成记录里的规则与上游」重算：规则在完成之后变了，
        # 不重开已完成的单元（§1.8），但记录的计数必须与当时的证据一致。
        hist_counter = counter
        hist_clean_nos: list[int] | None = None
        if common_ok and counter < config.CLEAN_ROUNDS_NEEDED:
            try:
                _hf, hist_counter, _e, _fc = simulate(
                    gv, doc, unit, rounds, author, str(done_rec.get("rules")),
                    dict(done_rec.get("upstream") or {}), head, units,
                    record_meta=False)
                hist_clean_nos = [r.n for r in rounds if r.clean_rounds > 0]
            except Exception:
                hist_counter = counter
        if (common_ok and hist_counter >= config.CLEAN_ROUNDS_NEEDED
                and done_rec.get("counter") == hist_counter):
            status = "done"
        else:
            status = "changed_after_done"
    elif not resumed and (handoff or (
            len(rounds) >= config.ROUNDS_MAX
            and counter < config.CLEAN_ROUNDS_NEEDED)):
        status = "handed_off"
    else:
        if _author_targets(findings):
            status = "needs_author"
    # 产物不存在：主对话还没写（或删了）；直接指作者，不要派发/跑门。
    # 用 HEAD 判断，不读工作区：工作区删了未提交的产物不该改变状态。
    if status not in ("evidence_broken", "done") and gv.show(head, unit.path) is None:
        status = "waiting_artifact"
    # 下一步。`code` 是给主对话做机械分支用的（actor/action 只说明谁做什么，
    # 同一种 action 现在也会对应几种原因，reason 是给人看的，不参与判定）。
    nxt: dict = {"action": "", "code": "", "reason": ""}
    open_fix = [f for f in findings.values() if f.state in ("open", "fixed")]
    open_only = [f for f in open_fix if f.state == "open"]
    fixed_only = [f for f in open_fix if f.state == "fixed"]
    if status in ("evidence_broken",):
        nxt = {"action": "author", "code": "evidence_broken",
               "reason": "证据损坏：" + errors[0]}
    elif status == "done":
        nxt = {"action": "done", "code": "done", "reason": "单元已完成"}
    elif status == "handed_off":
        nxt = {"action": "handoff",
               "code": ("rounds_exhausted" if len(rounds) >= config.ROUNDS_MAX
                        and counter < config.CLEAN_ROUNDS_NEEDED else "handed_off"),
               "reason": ("轮数已到预算" if len(rounds) >= config.ROUNDS_MAX
                          else "已移交（作者可用 `wf5 unhandoff` 恢复）")}
    elif status == "needs_author":
        nxt = {"action": "author", "code": "targets_three_rounds",
               "reason": "这些目标已经三次仍成立（或同位置三轮报阻断）："
                         + ", ".join(_author_targets(findings))}
    elif status == "waiting_artifact":
        nxt = {"action": "author", "code": "artifact_missing",
               "reason": f"本单元的产物还不存在：{unit.path}；先在主对话撰写并提交"}
    elif open_only:
        nxt = {"action": "fix", "code": "open_findings",
               "findings": [{"id": f.id, "level": f.level, "location": f.location,
                             "claim": f.claim, "fix": f.fix, "state": f.state,
                             "fix_commit": f.fix_commit, "by": f.by}
                            for f in open_only]}
    elif fixed_only and upstream_ready:
        nxt = {"action": "round", "code": "confirm_fixed",
               "reason": "有已修复、等提出者确认的 finding：" + ", ".join(f.id for f in fixed_only),
               "confirm": [f.id for f in fixed_only]}
    elif not upstream_ready:
        bad = [ik for ik, s in up_states.items() if s.status != "done"]
        nxt = {"action": "upstream", "code": "upstream_unfinished",
               "reason": "上游单元未完成：" + ", ".join(bad)}
    elif status == "changed_after_done" and done_rec is not None and (
            isinstance(done_rec.get("gates"), dict)
            and set(done_rec["gates"]) != unit_gates):
        # 门集合变了优先于「门没跑」：缺的门是表变出来的，不是没跑。
        nxt = {"action": "author", "code": "gate_set_changed",
               "reason": "完成之后单元表的门集合变了：完成记录 "
                         f"{sorted(set(done_rec.get('gates') or {}))} vs 当前 "
                         f"{sorted(unit_gates)}；按规则表不该在跑文档期间改"}
    elif failed:
        nxt = {"action": "gates", "code": "gate_failed",
               "reason": "门失败：先修因，再跑 `wf5 gates` 重跑门："
                         + ", ".join(failed), "gate_failures": failed}
    elif (counter >= config.CLEAN_ROUNDS_NEEDED and len(rounds) > config.ROUNDS_MAX
          and not resumed):
        nxt = {"action": "handoff", "code": "late_convergence",
               "reason": f"收敛发生在轮数预算之后（{len(rounds)} > {config.ROUNDS_MAX}）；"
                         f"作者确认后用 `wf5 unhandoff --unit {key}` 恢复并 done"}
    elif counter >= config.CLEAN_ROUNDS_NEEDED and not ok:
        nxt = {"action": "gates", "code": "gate_missing",
               "reason": "计数已经到 2；先跑门（`wf5 done` 会先跑门再宣布完成）："
                         + ", ".join(missing)}
    elif counter >= config.CLEAN_ROUNDS_NEEDED:
        nxt = {"action": "done", "code": "converged",
               "reason": f"连续 {counter} 轮没有 P0/P1/P2，且没有未结 finding"}
    elif len(rounds) >= config.ROUNDS_MAX and not resumed:
        nxt = {"action": "handoff", "code": "rounds_exhausted",
               "reason": f"轮数已到预算 {config.ROUNDS_MAX}，计数只有 {counter}；"
                         f"作者确认后用 `wf5 unhandoff --unit {key}` 恢复"}
    else:
        why = []
        code = "need_round"
        if rounds:
            r = rounds[-1]
            if not r.rules_ok:
                why.append("规则在上一轮之后变了")
                code = "rules_changed"
            if not r.upstream_ok:
                why.append("上游在上一轮之后变了")
                code = "upstream_changed"
        if rounds and final_change:
            why.append("最后一轮之后有实质提交")
            code = "content_changed"
        if status == "changed_after_done":
            why.insert(0, "完成之后内容有实质改动（重新评审收敛后可再 done）")
            code = "reopen_after_done"
        nxt = {"action": "round", "code": code,
               "reason": "；".join(why) or f"还差 {config.CLEAN_ROUNDS_NEEDED - counter} 轮洁净轮"}
    delta = (_code_delta(gv, doc, unit, rounds, head)
             if include_code_delta and unit.kind == "design" and rounds else {})
    clean_nos = (hist_clean_nos if (status == "done" and hist_clean_nos is not None)
                 else [r.n for r in rounds if r.clean_rounds > 0])
    want_clean = set(clean_nos[-config.CLEAN_ROUNDS_NEEDED:])
    clean_round_models = [
        {"round": r.n, "model": r.model, "roles": dict(r.role_models)}
        for r in rounds if r.n in want_clean
    ]
    st = UnitState(doc=doc, unit=key, kind=unit.kind, head=head, rules=rules,
                   rounds=rounds, findings=findings, counter=counter, status=status,
                   next=nxt, gates_green=ok, missing_gates=missing, failed_gates=failed,
                   upstream=upstream_now, upstream_ready=upstream_ready,
                   done_record=done_rec, errors=errors, warnings=warnings,
                   code_delta=delta, clean_round_models=clean_round_models)
    _memo[key] = st
    return st


def doc_state(doc: str, root: Path | None = None,
              units: dict[str, table.Unit] | None = None,
              include_code_delta: bool = True) -> dict[str, UnitState]:
    gv = gitview.GitView(Path(root) if root else config.root())
    units = units if units is not None else table.units_for(doc)
    memo: dict[str, UnitState] = {}
    with gv.at_head(gv.head()):
        return {k: unit_state(doc, k, root, gv, units, memo, include_code_delta=include_code_delta)
                for k in units}


def doc_next(doc: str, root: Path | None = None,
             units: dict[str, table.Unit] | None = None) -> dict:
    """整篇的下一步：按单元顺序找第一个没完成的单元。

    惰性逐单元：找到第一个未完成就返回，不再算后面所有单元（复杂篇的 next 从分钟级降到秒级）。
    `status` 仍可显式要全表。
    """
    units = units if units is not None else table.units_for(doc)
    root = Path(root) if root else config.root()
    gv = gitview.GitView(root)
    memo: dict[str, UnitState] = {}
    with gv.at_head(gv.head()):
        for k in units:
            st = unit_state(doc, k, root, gv, units, memo, include_code_delta=False)
            if st.status != "done":
                out = {"unit": k, "status": st.status, **st.next}
                if st.errors:
                    out["errors"] = st.errors[:5]
                return out
    return {"unit": "", "status": "done", "action": "done", "code": "all_done",
            "reason": "全部单元完成"}
