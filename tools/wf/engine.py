"""engine — plan / result / decide / gates / verify / progress 的规则。

全部状态都从三样东西重算：git 对象、harness 会话库、只追加的事件账本。
账本里没有可以改写的「状态」字段；收敛与否每次由 verify() 重新算。

一条 verdict 登记时带着它的**依据集**：该位置本身的内容 blob，加上它引用的上游条目的 blob。
依据集里任何一个 blob 变了，这条 verdict 就过期。这是「按位置继承」的全部含义。
"""
from __future__ import annotations

import datetime
import functools
import hashlib
import json
import math
import os
import re
import secrets
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from . import gitio, harness, ledger, positions, report, table

ROOT = Path(__file__).resolve().parents[2]
# 作者 2026-12-01 裁决：P0/P1/P2 必须在**当轮**全部修完才能进下一轮；
# 只有连续两轮「仅出现 P3」才意味着收敛。P2 因此是阻断级。
BLOCKING = ("P0", "P1", "P2")
# ESCALATE 只接受的阻断类型（封闭列表）。不在表里的「修不了」不算升级理由。
BLOCKERS = ("code-unfreeze", "fact-unobtainable")

# 开轮起因只有三种（旧名仍然接受，归入新名，账本里旧轮次的字符串不动）：
#   首次      本单元还没有轮次
#   重判      再判一轮：有位置没有有效 verdict、有未决 finding、缺派发、规则变了，
#              或者洁净轮还没凑够（没有需要补判的位置时，对全部位置重判）
#   作者指令  作者在上一轮之后亲自下过 author 事件
# 「确认轮」不是一种独立的轮（2026-12-04 作者裁决，删除该概念）。收敛只由一个计数器判定：
# 某一轮出现 P0/P1/P2——新报出的、或对旧 finding 维持 OPEN 的——计数器清零；否则加一；
# 加到 2 且最后一轮是全量轮才收敛。需要再多一轮洁净时，开的就是普通的重判轮。
# 旧的 重派 / 依据集变化 / 规则变化 / 裁决 / 确认 / 清扫 都归入 重判。
CAUSES = ("首次", "重判", "作者指令")
CODE_REF_CSV = "rewrite-notes/meta/db/doc_code_ref.csv"   # 本篇 C 源清单（code 单元代码集的来源之一）
DRAFT_MARK = "DRAFT"                   # 账本目录里的这个文件标记「草稿账本」
STUCK_AFTER = 4                     # 同一轮同一角色连续作废多少次后 next 不再建议重派
CAUSE_ALIASES = {"重派": "重判", "依据集变化": "重判", "规则变化": "重判", "裁决": "重判",
                 "确认": "重判", "清扫": "重判"}


def canonical_cause(cause: str) -> str:
    return CAUSE_ALIASES.get(cause, cause)


# 没有结束标记的报告是中途落盘的骨架：子代理还没写完。它的 finding 是占位行，不是评审结论。
SKELETON_REASON = f"报告最后一行不是 {report.END_MARKER}"


def is_skeleton_dispatch(e: dict) -> bool:
    """这次派发是不是「把骨架当终稿登记」：作废，且作废原因里有「没有结束标记」。"""
    return bool(e.get("void")) and any(
        str(r).startswith(SKELETON_REASON) for r in e.get("reasons") or [])


class EngineError(RuntimeError):
    pass


# ---------------------------------------------------------------------------
# 产物的当前视图
# ---------------------------------------------------------------------------
@dataclass
class View:
    doc: str
    unit: table.Unit
    text: str
    lines: list[str]
    positions: list[positions.Position]
    entries: dict[str, positions.Position]      # 本单元自己的可引用条目
    head: str
    dirty: list[str]
    blobs: dict[str, str] = field(default_factory=dict)   # 依赖键 → blob

    def required(self) -> list[positions.Position]:
        """必须有 verdict 的位置：有正文的那些（只有标题的节由阅读回执覆盖）。"""
        return [p for p in self.positions if _has_content(p, self.lines)]

    def location_path(self, location: str) -> str | None:
        """位置 → 它所在的文件。位置属于本单元或本单元的条目时给出路径，否则 None。"""
        own = {p.id for p in self.positions} | set(self.entries)
        if location in own:
            return self.unit.path
        if self._entries_owner and location in self._entries_owner:
            return self._entries_owner[location]
        return None

    _entries_owner: dict[str, str] = field(default_factory=dict)
    upstream: dict[str, str] = field(default_factory=dict)   # 上游单元 key → 全文


def _has_content(p: positions.Position, lines: list[str]) -> bool:
    for n in range(p.start, p.end + 1):
        raw = lines[n - 1]
        if raw.strip() and not raw.lstrip().startswith("#"):
            return True
    return False


def split_positions(text: str, unit) -> list[positions.Position]:
    """`unit` 可以是一个 table.Unit，也可以是旧的 kind 字符串（测试用）。"""
    kind = getattr(unit, "kind", unit)
    chapters = getattr(unit, "chapters", ())
    if kind == "scope":
        return positions.scope_items(text)
    if kind == "fact":
        return positions.fact_entries(text)
    if kind == "doc":
        return positions.doc_chapter_positions(text, chapters, 3)
    if kind == "seam":
        return positions.doc_chapter_positions(text, chapters, 2)
    if kind == "design":
        return positions.markdown_sections(text, 3)
    return positions.markdown_sections(text, 3)


def own_entries(text: str, unit) -> dict[str, positions.Position]:
    kind = getattr(unit, "kind", unit)
    if kind == "scope":
        return positions.scope_entries(text)
    if kind == "fact":
        return {p.id: p for p in positions.fact_entries(text) if p.kind == "entry"}
    if kind in ("doc", "seam"):
        return positions.doc_entries(text, getattr(unit, "chapters", ()))
    if kind == "design":
        return positions.doc_entries(text)
    return positions.outline_entries(text)


def _read(path: str, root: Path | None = None) -> str:
    return ((root or ROOT) / path).read_text(encoding="utf-8")


WF_READ_ONLY = frozenset({"preflight", "dispatch-check", "verify", "progress", "handover", "audit", "next"})
WF_WRITES = frozenset({"plan", "result", "decide", "gates", "author", "recover", "draft-init"})


def _wf_subcommands(cmd: str) -> list[str]:
    """一条 shell 命令里全部 `python3 -m tools.wf …` 调用的子命令（没有调用则空表；认不出子命令记 ""）。

    按位置取：`tools.wf` 之后第一个不是选项、也不是 `--ledger/--runs` 的词。
    不用正则在整条命令里找关键词——`plan.json`、`--report x/author-notes.md` 这类路径里的词会误伤。
    整条命令都扫：用 `&&` 把 decide 串在一条只读命令后面也躲不过去。
    """
    toks = cmd.split()
    out: list[str] = []
    i = 0
    while i < len(toks):
        if toks[i] not in ("tools.wf", "tools/wf/__main__.py"):
            i += 1
            continue
        j = i + 1
        sub = ""
        while j < len(toks):
            t2 = toks[j]
            if t2 in ("--ledger", "--runs"):
                j += 2
                continue
            if t2.startswith("--"):
                if t2 == "--self-test":
                    sub = "self-test"
                j += 1
                continue
            # 子命令后面可能紧挨着 shell 符号：`$(python3 -m tools.wf decide)`、`` `… decide` ``
            bare = t2.strip(")`;|&\"'")
            if re.fullmatch(r"[a-z][a-z-]*", bare):
                sub = bare
            j += 1
            break
        out.append(sub)
        i = j
    return out



def _stamps_converged(fn):
    """写操作收尾：这次调用涉及的单元若已收敛，记一笔收敛标记（`Engine._stamp_converged`）。"""
    @functools.wraps(fn)
    def wrapper(self, *a, **kw):
        n0 = len(self.events())
        out = fn(self, *a, **kw)
        todo: set[tuple[str, str]] = set()
        for e in self.events()[n0:]:
            doc, key = e.get("doc"), e.get("unit")
            if doc and key:
                todo.add((doc, key))
            elif doc:        # 作者 resolve / defer / reclassify 只带篇名：这一篇的每个单元都看
                todo.update((doc, k) for k in self.docs.get(doc, ()))
        for doc, key in sorted(todo):
            self._stamp_converged(doc, key)
        return out
    return wrapper


class Engine:
    def __init__(self, ledger_dir: Path, run_dir: Path, hy=None, root: Path = ROOT,
                 units: dict | None = None, docs: dict | None = None):
        self.root = Path(root)
        # 目录参数一律按仓库根解析成绝对路径。`--ledger tmp/x/ledger --runs tmp/x/runs`
        # 这种相对写法是夜间脚本与草稿账本的正常用法，旧实现直接 `Path(arg)` 保留相对形式，
        # 后面的 `ppath.relative_to(self.root)` 就会抛 ValueError（plan 直接崩）。
        # 绝对路径与之前的默认值行为不变。
        self.ledger_dir = self._abs(ledger_dir)
        self.run_dir = self._abs(run_dir)
        self.hy = hy or harness          # 测试里换成脚本化的假 harness
        self.units = units if units is not None else table.UNITS
        self.docs = docs if docs is not None else table.DOCS
        self._per_doc = units is None
        self._view_cache: dict[tuple, View] = {}
        self._verify_cache: dict[tuple, dict] = {}
        self._blobmap_cache: dict[tuple, dict] = {}
        self._plan_cache: dict[str, dict | None] = {}
        self._git_cache: dict[tuple, object] = {}        # ls-files / 代码集清单（按 head 与文件签名）
        self._code_blobs_cache: dict[tuple, dict] = {}
        self._events: list[dict] | None = None
        self._events_sig: tuple | None = None
        self._fp: str | None = None
        self._fp_sig: tuple | None = None
        # 草稿账本：目录里有 DRAFT 标记文件。用来让便宜/免费的模型先把整篇跑一遍——
        # 派发、读回执、报告出处、修复提交这些「真做事」的要求一样不少，只有两处不同：
        # 不限模型档位；它的「收敛」不是完成证据（作者终审 pass 被拒）。
        # 正式账本即使被追加进草稿轮的事件，也会在 events() 里整体剔除。
        self.draft = (self.ledger_dir / DRAFT_MARK).is_file()
        errs = ledger.verify_append_only(self.ledger_dir, self.root)
        self._ledger_errs = errs
        # 「还没有任何提交」只是未入库（ledger_anchor 另行报告）；其余任何一条都是硬错误，
        # 包括工作区账本相对最后一次提交不是只追加。
        hard = [e for e in errs if "还没有任何提交" not in e]
        if hard:
            raise EngineError("账本只追加核验失败：" + "；".join(hard[:3]))

    def unit_for(self, doc: str, key: str) -> table.Unit:
        if doc not in self.docs or key not in self.docs[doc]:
            raise EngineError(f"未登记：{doc} / {key}")
        if self._per_doc:
            return table.units_for(doc)[key]
        return self.units[key]

    # -- 视图 ---------------------------------------------------------------
    # -- code 单元的代码集（me-agent 2026-12-03 判决 D2）------------------------
    def _ls_files(self, rel: str) -> list[str]:
        """`rel` 目录下 git 跟踪的文件（仓库相对路径）。按 head 缓存。"""
        ck = ("ls", gitio.head(self.root), rel)
        if ck not in self._git_cache:
            out = gitio._git("ls-files", "--", rel, root=self.root)
            self._git_cache[ck] = [x for x in out.split("\n") if x.strip()]
        return self._git_cache[ck]                       # type: ignore[return-value]

    def _package_dirs(self) -> dict[str, str]:
        """workspace 包名 → 目录（仓库相对）。只读 os/Cargo.toml 与各成员的 [package] name；
        verify 里不跑 cargo。"""
        ck = ("pkgs", gitio.head(self.root))
        if ck in self._git_cache:
            return self._git_cache[ck]                   # type: ignore[return-value]
        out: dict[str, str] = {}
        ws = self.root / "os" / "Cargo.toml"
        if ws.is_file():
            m = re.search(r"(?ms)^\[workspace\](.*?)(?=^\[|\Z)", ws.read_text(encoding="utf-8"))
            members = re.findall(r'"([^"]+)"', m.group(1)) if m else []
            dirs: list[Path] = []
            for mem in members:
                if "*" in mem or "?" in mem:
                    dirs += sorted(x for x in (self.root / "os").glob(mem) if x.is_dir())
                elif (self.root / "os" / mem).is_dir():
                    dirs.append(self.root / "os" / mem)
            for d in dirs:
                cm = d / "Cargo.toml"
                if not cm.is_file():
                    continue
                pm = re.search(r'(?m)^\s*name\s*=\s*"([^"]+)"', cm.read_text(encoding="utf-8"))
                if pm:
                    out[pm.group(1)] = d.relative_to(self.root).as_posix()
        self._git_cache[ck] = out
        return out

    AMBIGUOUS_RS = 8       # 裸文件名在 os/ 下命中这么多处（lib.rs、main.rs 之类）就不再有定位意义

    def _code_set(self, doc: str, unit) -> tuple[list[str], str]:
        """本篇代码集（判决 6 的 S1：本篇设计声明的落点）与 test-scope 裁决文件路径。

        两源：doc_code_ref.csv 里本篇的 C 真值 ∪ 设计文档引用的 os/ 路径（含裸 *.rs 文件名按
        os/ 树 basename 解析，多处命中取并集；命中过多的通用名没有定位意义，跳过）。

        **不并入 test-scope 的包目录**：test-scope 说的是「回归要跑哪些包」，不是「本篇写了
        哪些代码」。D01 上第三源把代码集撑到 282 个 Rust 文件 / 17 万行，CE 门与 design-review
        的必读都被后续篇目的代码淹没（me-agent ruling-6 R1）。回归范围仍由 @scope 哈希与
        cargo-test/qemu 门盯住。
        """
        from . import regress_gate
        scope_rel = regress_gate.scope_files(unit.path)[0]
        ck = ("set", doc, unit.path, gitio.head(self.root),
              self._stat_sig([unit.path, scope_rel, CODE_REF_CSV]))
        if ck in self._git_cache:
            return self._git_cache[ck]                   # type: ignore[return-value]
        files = {q for q in table._code_refs(doc) if (self.root / q).is_file()}
        text = _read(unit.path, self.root)
        for m in re.finditer(r"os/[A-Za-z0-9_./-]*[A-Za-z0-9_]", text):
            q = m.group(0)
            fp = self.root / q
            if fp.is_file():
                files.add(q)
            elif fp.is_dir():
                files.update(self._ls_files(q))
        by_base: dict[str, list[str]] = {}
        for q in self._ls_files("os"):
            if q.endswith(".rs"):
                by_base.setdefault(q.rsplit("/", 1)[-1], []).append(q)
        for m in re.finditer(r"(?<![A-Za-z0-9_./-])([A-Za-z0-9_-]+\.rs)(?![A-Za-z0-9_])", text):
            hits = by_base.get(m.group(1), [])
            if 0 < len(hits) <= self.AMBIGUOUS_RS:
                files.update(hits)
        res = (sorted(files), scope_rel)
        self._git_cache[ck] = res
        return res

    def _ce_files(self, doc: str, unit) -> list[str]:
        """CE 机械门（CE-01/03/04）的被审清单：S1 ∩ os/**/*.rs，去掉宿主构建脚本、集成测试
        与 QEMU 脚本目录（ruling-6 R1.3）。

        build.rs 跑在宿主 std 上；`/tests/` 是集成测试，合法使用 std；`os/qemu-tests/` 不是
        库代码。读集不过滤这些，design-review 仍能看到被设计文档引用的测试文件。
        """
        files, _ = self._code_set(doc, unit)
        return [q for q in files
                if q.startswith("os/") and q.endswith(".rs")
                and not q.endswith("/build.rs")
                and "/tests/" not in q
                and not q.startswith("os/qemu-tests/")]

    def _code_set_blobs(self, doc: str, unit) -> dict[str, str]:
        """代码集聚合哈希与两份范围文件的内容哈希，键以 @ 开头（@ 不会与单元键、条目 id 撞前缀）。

        聚合而不是逐文件键：失效语义相同（集内任何文件变化 → 哈希变 → verdict 过期），账本每条
        事件只多三个键。按文件 (mtime, size) 签名缓存，同进程内改了代码也会重算。"""
        files, scope_rel = self._code_set(doc, unit)
        sig = self._stat_sig(files + [scope_rel, CODE_REF_CSV])
        ck = (doc, unit.path, sig)
        if ck in self._code_blobs_cache:
            return self._code_blobs_cache[ck]

        def _fb(rel: str) -> str:
            fp = self.root / rel
            return hashlib.sha256(fp.read_bytes()).hexdigest() if fp.is_file() else ""

        h = hashlib.sha256()
        for q in files:
            fp = self.root / q
            h.update(q.encode("utf-8") + b"\0")
            h.update(hashlib.sha256(fp.read_bytes()).digest() if fp.is_file() else b"missing")
        res = {f"@codeset:{doc}": h.hexdigest(), f"@scope:{scope_rel}": _fb(scope_rel),
               f"@meta:{CODE_REF_CSV}": _fb(CODE_REF_CSV)}
        self._code_blobs_cache[ck] = res
        return res

    def _code_dep_keys(self, doc: str, key: str) -> list[str]:
        return [k for k in self.view(doc, key).blobs if k.startswith("@")]

    def _verdict_deps_current(self, doc: str, key: str, deps: dict, bm: dict[str, str],
                              extra: dict[str, str] | None = None) -> bool:
        """verdict 的依据集是否仍是当前的。design 单元另有 fail-closed 要求：deps 必须带上
        本篇代码集的三个键——旧账本里没有它们的 verdict 一律过期（迁移不需要改写历史事件）。"""
        if not self._deps_current(deps, bm, extra):
            return False
        if key and self.unit_for(doc, key).kind == "design":
            return all(k in deps for k in self._code_dep_keys(doc, key))
        return True

    def _stat_sig(self, paths: list[str]) -> tuple:
        sig = []
        for p in paths:
            fp = self.root / p
            try:
                st = fp.stat()
                sig.append((p, st.st_mtime_ns, st.st_size))
            except OSError:
                sig.append((p, 0, 0))
        return tuple(sig)

    def _view_key(self, doc: str, key: str, unit: table.Unit) -> tuple:
        paths = [unit.path] + [self.unit_for(doc, ik).path for ik in unit.inputs]
        base = (doc, key, gitio.head(self.root), self._stat_sig(paths))
        if unit.kind == "design":
            # 代码集变了（哪怕没提交）视图也要重算
            return base + tuple(sorted(self._code_set_blobs(doc, unit).items()))
        return base

    def view(self, doc: str, key: str) -> View:
        unit = self.unit_for(doc, key)
        ck = self._view_key(doc, key, unit)
        if ck in self._view_cache:
            return self._view_cache[ck]
        text = _read(unit.path, self.root)
        lines = text.split("\n")
        v = View(doc=doc, unit=unit, text=text, lines=lines,
                 positions=split_positions(text, unit),
                 entries=own_entries(text, unit),
                 head=gitio.head(self.root),
                 # design 单元的被审对象包括 os/ 的代码：代码没提交就拒绝开轮/跑门，
                 # 否则门跑在工作区、PASS 却绑到 HEAD 的 os@HEAD（ruling-6 R4.3）。
                 dirty=gitio.is_clean([unit.path] + (["os"] if unit.kind == "design" else []),
                                      self.root))
        unit_blob = hashlib.sha256(text.encode("utf-8")).hexdigest()
        for p in v.positions:
            v.blobs[f"{key}:{p.id}"] = p.blob(lines)
        if unit.strict_revalidate:
            v.blobs[f"{key}:__unit__"] = unit_blob
        for p in v.entries.values():
            v.blobs[p.id] = p.blob(lines)
        if unit.kind == "design":
            v.blobs.update(self._code_set_blobs(doc, unit))
        # 上游单元的条目与位置：它们的 id 可以被本单元的 verdict 引用
        for ik in unit.inputs:
            iu = self.unit_for(doc, ik)
            itext = _read(iu.path, self.root)
            ilines = itext.split("\n")
            for p in own_entries(itext, iu).values():
                if p.id in v.entries and unit.kind in ("doc", "seam"):
                    # 正文单元自己的 §N.M 优先；但上游条目要能被引用，所以用
                    # `<unit>:§N.M` 的限定 id 同时登记（提示里只给这两种写法）。
                    v.blobs[f"{ik}:{p.id}"] = p.blob(ilines)
                    v._entries_owner[f"{ik}:{p.id}"] = iu.path
                    continue
                v.blobs[p.id] = p.blob(ilines)
                v._entries_owner[p.id] = iu.path
            for p in split_positions(itext, iu.kind):
                v.blobs[f"{ik}:{p.id}"] = p.blob(ilines)
                v._entries_owner[f"{ik}:{p.id}"] = iu.path
            v.upstream[ik] = itext
            v.dirty += gitio.is_clean([iu.path], self.root)
        if unit.kind not in ("doc", "seam") and not positions.partition_ok(text, v.positions):
            raise EngineError(f"{unit.path} 的位置切分不重不漏校验失败")
        self._view_cache[ck] = v
        return v

    def _abs(self, p) -> Path:
        """把目录参数解析成绝对路径：相对路径按仓库根解释，绝对路径原样。

        夜间脚本、草稿账本、隔离复验都用 `--ledger tmp/…` 这种相对写法；
        不归一的话 `Path(...).relative_to(self.root)` 会抛 ValueError（plan 直接崩，
        2026-12-04 在 `tmp/wf-smoke` 上复现）。
        """
        q = Path(p)
        return q if q.is_absolute() else (self.root / q)

    def events(self) -> list[dict]:
        """账本事件。按文件 (mtime_ns, size) 缓存：账本只追加，文件一变签名就变。

        没有缓存时一次 verify 要把十几 MB 的 JSONL 重新读取并解析几百遍
        （实测 491 遍 / 108 秒，全部花在重复解析上），每个命令都要付这笔时间。
        """
        p = self.ledger_dir / ledger.EVENTS
        try:
            st = p.stat()
            sig = (st.st_mtime_ns, st.st_size)
        except OSError:
            sig = None
        if self._events is not None and sig == self._events_sig:
            return self._events
        evs = ledger.read_all(self.ledger_dir)
        if not self.draft:
            draft_rounds = {e.get("round_id") for e in evs
                            if e["kind"] == "round" and e.get("draft")}
            if draft_rounds:
                evs = [e for e in evs if e["kind"] == "note"
                       or e.get("round_id") not in draft_rounds]
        self._events, self._events_sig = evs, sig
        return evs

    # -- plan ---------------------------------------------------------------
    def _last_round(self, doc: str, key: str) -> dict | None:
        return next((e for e in reversed(self.events())
                     if e["kind"] == "round" and e.get("doc") == doc
                     and e.get("unit") == key), None)

    def _author_events_since(self, doc: str, last: dict) -> list[dict]:
        """上一轮之后、发生在本篇上的作者事件（不含主对话自己登记的 decide）。"""
        return [e for e in self.events()
                if e.get("doc") == doc and e.get("seq", 0) > last.get("seq", 0)
                and e["kind"] in ("author-read", "author-defer", "author-resolve",
                                  "reclassify")]

    def _idle_since_last_round(self, doc: str, key: str, last: dict) -> bool:
        """上一轮之后是否「什么都没发生」。

        全部成立才算空转：上一轮每个计划角色都有有效报告；上一轮没有登记任何新 finding；
        上一轮开轮时的 head 之后没有提交触及本单元或它的上游；没有 decide / 作者事件；
        规则指纹没变。
        这时再开一轮不可能带来新信息——作者的要求是「任一轮零新增有效结论即停并报告」。
        """
        evs = self.events()
        rid = last["round_id"]
        ds = [e for e in evs if e["kind"] == "dispatch" and e.get("round_id") == rid]
        planned = set(last.get("roles") or ())
        got = {e.get("role") for e in ds if not e.get("void")}
        if not ds or (planned and not planned <= got):
            return False                  # 没派发过，或还有角色缺有效报告：需要补
        if any(e["kind"] == "finding" and e.get("doc") == doc and e.get("round_id") == rid
               for e in evs):
            return False
        unit = self.unit_for(doc, key)
        watch = [unit.path] + [self.unit_for(doc, ik).path for ik in unit.inputs]
        if unit.kind == "design":
            watch.append("os")               # code 单元的修复落在 os/
        if any(e.get("doc") == doc and e.get("seq", 0) > last.get("seq", 0)
               and e["kind"] in ("decide", "author-read", "author-defer", "author-resolve",
                                 "reclassify") for e in evs):
            return False
        try:
            ppath = self.root / (last.get("plan_path") or "")
            if not ppath.is_file():
                return False
            lplan = json.loads(ppath.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return False
        if lplan.get("rules") != self.rules_fingerprint():
            return False
        # 「此后有提交」按提交区间算（上一轮 plan 时的 head..HEAD），不按时间戳：
        # `git commit` 之后立刻开轮是常态，同一秒里的提交用时间戳分不出先后。
        base = lplan.get("head") or last.get("head") or ""
        if not base or gitio.commits_touching(watch, base, self.root):
            return False
        return True

    @_stamps_converged
    def plan(self, doc: str, key: str, cause: str, notes: str = "") -> dict:
        cause = canonical_cause(cause)
        if cause not in CAUSES:
            raise EngineError(f"未知的起因 {cause}：只能是 " + " / ".join(CAUSES))
        unit = self.unit_for(doc, key)
        v = self.view(doc, key)
        errs: list[str] = []
        if v.dirty:
            errs.append("工作区与 HEAD 不一致，评审读到的将不是已提交的内容："
                        + ", ".join(v.dirty))
        # 上游收敛检查对所有起因都生效（旧实现只在「首次」检查，作者指令/重派可绕过）。
        # 但「上游只是缺门 PASS」时不该锁死下游：先让调用方跑门。这里把「缺门」与
        # 「真有未决/未覆盖」分开报，`next` 会先给上游 gates。
        for ik in unit.inputs:
            up = self.verify(doc, ik)
            if not up["converged"]:
                why = []
                if up["gates_missing"]:
                    why.append("门未过:" + ",".join(up["gates_missing"]))
                if up["open_blocking"]:
                    why.append("未决:P0/P1")
                if any(up["uncovered"].values()):
                    why.append("未覆盖")
                errs.append(f"上游单元 {ik} 尚未收敛（{'；'.join(why) or '其它'}）")
        # 上一次修复决策里标了 FIX 的，必须已有触及该位置的提交
        pending = self._undone_fix_commits(doc, key)
        if pending:
            errs.append("上一次修复决策里标了 FIX 却没有对应提交："
                        + ", ".join(pending))
        last_round = self._last_round(doc, key)
        state = self.verify(doc, key)
        roles = list(unit.roles)
        known = {r.name for r in roles}
        own_locs = {p.id for p in v.positions} | set(v.entries)
        cross_need: dict[str, list[str]] = {}
        for f in state["open_findings"]:
            if (f["state"] == "open" and f["by"] not in known and f["by"] != "author"
                    and f["location"] in own_locs):
                brief = table.role_brief(self, f["by"])
                roles.append(table.Role(f["by"], brief))
                known.add(f["by"])
                cross_need[f["by"]] = sorted({x["location"] for x in state["open_findings"]
                                              if x["by"] == f["by"] and x["state"] == "open"
                                              and x["location"] in own_locs})
        need: dict[str, list[str]] = {}
        required_clean = getattr(unit, "clean_rounds_required", 2)
        # 这一轮按全量开（安排全部位置）：没有未决 finding，且
        #   ① 洁净轮还没凑够、位置都已覆盖（计数要的那一轮）；或
        #   ② 已经有一轮洁净、只是有位置要补判（修复联动到的）：收尾前的通读就用这一轮完成，
        #      不再开「只判几处」的部分轮——部分轮修一次过期一次，全量轮永远凑不上（D01
        #      body-ch12 r03–r17、outline-ch12 43 轮）。
        counter_pending = (not state["open_blocking"] and not state["open_p3"]
                           and not state["converged"]
                           and ((self._clean_rounds(doc, key) >= 1
                                 and any(state["uncovered"].values()))
                                or (not any(state["uncovered"].values())
                                    and self._clean_rounds(doc, key) < required_clean)))
        for role in roles:
            if role.name in cross_need:
                need[role.name] = cross_need[role.name]      # 跨单元提出者只判自己的 finding
                continue
            cov = state["coverage"].get(role.name, {})
            need[role.name] = [p.id for p in v.required() if not cov.get(p.id)]
            # 角色自己的未决 finding 必须留在本轮必判位置里：否则上游依赖变化
            # 让旧 RESOLVED 过期时，角色拿到的是「轮外，写 OPEN」，永远结不掉。
            for f in state["open_findings"]:
                if (f["state"] == "open" and f["location"] in own_locs
                        and f["location"] not in need[role.name]
                        and (f["by"] == role.name or f["by"] == "author")):
                    # 作者退回的 finding 由本单元每个角色重判（没有名为 author 的评审角色）
                    need[role.name].append(f["location"])
            if counter_pending:
                # 本轮按全量开：对全部位置重判（不能只判挂着已 defer/backlog finding 的那一处）。
                need[role.name] = [p.id for p in v.required()]
            elif not need[role.name] and cause == "作者指令":
                # 作者指令下无缺覆盖位置：对全部位置再看一遍。
                # 其它情况（例如只为跨单元提出者开的一轮）不派发已全覆盖的角色——那是空转。
                need[role.name] = [p.id for p in v.required()]
        if cause == "首次":
            if last_round:
                errs.append("首次只能用于没有轮次的单元；已有轮次请用 重判 / 作者指令")
        elif cause == "作者指令":
            if last_round and not self._author_events_since(doc, last_round):
                errs.append("作者指令需要上一轮之后的作者事件"
                            "（author read/defer/resolve/reclassify）作为依据")
        else:
            # 空转闸：上一轮之后什么都没发生。但三种情况不算空转——
            # ① 上一轮没把活干完：还有位置没有有效 verdict（评审者写错了一行、漏判了一个位置），
            #    或漏了未决阻断 finding 的处置行，那些本身就是活；旧实现在这里拒绝开轮，而 next
            #    又只给「重判」，单元从此卡死（2026-12-04 模拟器 S3/S4 实测；漏判处置行见
            #    `_skipped_blocking`）。重复由 next 的 _uncovered_stuck / 漏判刹车兜底。
            # ② 洁净轮还没凑够：收敛要求连续两轮没有 P0–P2，这一轮就是计数器要的那一轮。
            skipped = self._skipped_blocking(doc, key, state)
            idle = (last_round is not None
                    and self._idle_since_last_round(doc, key, last_round)
                    and not any(state["uncovered"].values())
                    and not counter_pending
                    and not skipped)
            if last_round is None:
                errs.append("本单元还没有开过轮；第一次请用 首次")
            elif idle:
                errs.append(f"上一轮（{last_round['round_id']}）零新增，且此后没有任何变化"
                            "（无新 finding、无触及本单元或上游的提交、无 decide/作者事件、"
                            "规则未变、无缺派发）：不要为空转开轮")
            # 漏判刹车（与 next 同一判据）：同一条未决阻断 finding 连续 SKIPPED_STUCK 轮被安排给
            # 提出者却没有有效处置行，再开一轮只会重复漏判。挡住「不看 next、直接 plan」的绕行。
            # 只在位置已覆盖时生效：位置未覆盖时 next 走的是「未覆盖 → 重判」，由位置的漏判刹车负责。
            # 解除只有两条路（`_skipped_lifted`）：上一轮之后的作者事件、开轮后规则变了。
            stuck = {fid: n for fid, n in skipped.items() if n >= self.SKIPPED_STUCK}
            if (stuck and not any(state["uncovered"].values())
                    and not self._skipped_lifted(doc, last_round)):
                errs.append("不要为重复漏判开轮：" + self._skipped_stuck_why(doc, stuck))
            # 死锁闸（2026-12-04）：有未决阻断 finding、它指向的位置自最后一次 OPEN 后
            # 没变过、且这条 OPEN 之后还没给过决定 —— 再判一次只会原样再报同一个问题。
            # 这条同时挡住「主对话不看 next、直接 plan」的绕过路径。
            # 只对本单元角色提出的 finding 生效：跨单元提出者第一次落到本单元时，
            # 本单元自己的角色还没看过那份内容，先让它们判一轮是必要的。
            own_roles = {r.name for r in unit.roles}
            bm_ = self.blobmap(doc)
            needs_decide = [
                f for f in state["open_blocking"]
                if f.get("by") in own_roles
                and self._finding_unchanged_since_open(doc, f, bm_)
                and self._last_decision(doc, key, f["id"]) is None]
            if needs_decide:
                errs.append("有未决阻断 finding 的位置自最后一次 OPEN 后没变过、也还没给修复去向"
                            f"（{', '.join(f['id'] for f in needs_decide)}）：先 decide"
                            "（FIX 要改文件并提交；认为不是缺陷用 ADJUDICATE + 可核验反驳点）")
            open_now = bool(state["open_blocking"] or state["open_p3"]
                            or any(f.get("state") == "open"
                                   and f["id"] in self._deferred_ids(doc)
                                   for f in state["open_findings"]))
            actionable = (open_now or counter_pending
                          or state["missing_dispatches"] or state["gates_missing"]
                          or any(state["uncovered"].values())
                          or state.get("contested") or state.get("high_frequency"))
            if not actionable:
                errs.append("没有需要重判/重派的对象：所有位置有有效 verdict、无未决 finding、"
                            "无缺派发、门也过了；不要为空转开轮")
        if errs:
            raise EngineError("；".join(errs))
        n_round = 1 + sum(1 for e in self.events()
                          if e["kind"] == "round" and e.get("doc") == doc
                          and e.get("unit") == key)
        nonce = secrets.token_hex(8)
        rid = f"r{n_round:02d}-{nonce[:8]}"
        rdir = self.run_dir / doc.replace("/", "__") / key / rid
        (rdir / "reports").mkdir(parents=True, exist_ok=True)
        if cause != "首次":
            roles = [r for r in roles if need.get(r.name)] or roles
        prompts: dict[str, dict] = {}
        read_paths_by_role: dict[str, list[tuple[str, str]]] = {}
        defers = self._defer_events(doc)
        for role in roles:
            out_path = rdir / "reports" / f"{role.name}.md"
            pending_own = [
                {"id": f["id"], "level": f["level"], "location": f["location"],
                 "claim": f["claim"], "fix": f["fix"],
                 "defer": defers.get(f["id"]),
                 # 已登记的决定（ADJUDICATE 的反驳点 / FIX 的修法）必须随下一轮交给提出者：
                 # 旧实现只把决定的去向记进账本、从不传给评审者，提出者没有依据改变主张，
                 # 只能原样再报同一个 finding（D01 scope 的空转）。这是「决定之后仍有 OPEN」
                 # 时唯一的进展来源。作者 finding 上的旧 ADJUDICATE 不算（见 `_effective_decision`）。
                 "decision": self._effective_decision(doc, key, f["id"]),
                 "by": f["by"]}
                for f in state["open_findings"]
                # 作者退回的 finding 也要把主张与修法交给本单元角色：否则它只看到位置 id，
                # 只能写 OK（被判无效）或凭空写 RESOLVED，位置永远结不掉。
                if (f["by"] == role.name or f["by"] == "author") and f["state"] == "open"
            ]
            read_paths = self._read_paths(doc, unit, role, v, rdir)
            text = self._prompt(doc, unit, v, role, need[role.name], rid, cause,
                                out_path, pending_own, notes, nonce, read_paths)
            ppath = rdir / f"{role.name}.prompt.md"
            ppath.write_text(text, encoding="utf-8")
            prompt_rel = str(ppath.relative_to(self.root))
            out_rel = str(out_path.relative_to(self.root))
            boot = self._bootstrap(doc, unit, role, rid, nonce, prompt_rel, out_rel)
            (rdir / f"{role.name}.bootstrap.txt").write_text(boot, encoding="utf-8")
            # 任务说明本身也是必读：读回执要求子代理把它 100% 读完，且读到的必须就是
            # 账本记下的那一份（内容哈希与 plan 一致）。首条消息因此只需一段几十字的引子，
            # 主对话不必再把上万字的提示读进自己的上下文、再逐字抄一遍。
            read_paths_by_role[role.name] = [(prompt_rel, "你的任务说明")] + read_paths
            prompts[role.name] = {
                "path": prompt_rel,
                "sha": hashlib.sha256(text.encode("utf-8")).hexdigest(),
                "out": out_rel,
                "bootstrap": boot,
                "positions": need[role.name]}
        read_shas: dict[str, dict[str, str]] = {}
        for r in roles:
            watch = [path for path, _ in read_paths_by_role[r.name]]
            read_shas[r.name] = {}
            for path in watch:
                fp = self.root / path
                read_shas[r.name][path] = (hashlib.sha256(fp.read_bytes()).hexdigest()
                                           if fp.is_file() else "")
        plan_obj = {
            "round_id": rid, "doc": doc, "unit": key, "cause": cause, "nonce": nonce,
            "head": v.head, "read_shas": read_shas,
            "positions": [{"id": p.id, "label": p.label, "start": p.start, "end": p.end,
                           "blob": v.blobs[f"{key}:{p.id}"],
                           "has_content": _has_content(p, v.lines)}
                          for p in v.positions],
            "entries": {k: b for k, b in v.blobs.items()
                        if not k.startswith(f"{key}:") and not k.startswith("@")},
            "unit_blob": v.blobs.get(f"{key}:__unit__", ""),
            "prompts": prompts,
            "rules": self.rules_fingerprint(),
            # design 单元：本篇代码集的聚合哈希（@ 键），随 verdict 的依据集登记
            "code_set": {k: b for k, b in v.blobs.items() if k.startswith("@")},
        }
        (rdir / "plan.json").write_text(
            json.dumps(plan_obj, ensure_ascii=False, indent=1), encoding="utf-8")
        plan_sha = hashlib.sha256((rdir / "plan.json").read_bytes()).hexdigest()
        ev = ledger.append(self.ledger_dir, "round", round_id=rid, doc=doc, unit=key,
                           cause=cause, nonce=nonce, head=v.head,
                           at_ms=int(time.time() * 1000),
                           plan_path=str((rdir / "plan.json").relative_to(self.root)),
                           plan_sha=plan_sha,
                           prompt_shas={r: p["sha"] for r, p in prompts.items()},
                           bootstrap_shas={r: hashlib.sha256(
                               p["bootstrap"].encode("utf-8")).hexdigest()
                               for r, p in prompts.items()},
                           roles=list(prompts), notes=notes, draft=self.draft)
        return {"round_id": rid, "plan": plan_obj, "event": ev,
                "need": need, "rounds_before": n_round - 1}

    @staticmethod
    def _bootstrap(doc: str, unit, role, rid: str, nonce: str, prompt_rel: str,
                   out_rel: str) -> str:
        """子代理的首条消息：只负责让它去读工具生成的任务说明。

        完整性链：任务说明的内容哈希记在 round 事件里 → 读回执证明子代理逐行读到的
        就是这一份 → 首条消息必须逐字等于这段引子（主对话无法夹带「全部写 OK」之类的话）。
        nonce 写在引子里，`recover` 仍能按 nonce 反查未登记的子会话。
        """
        return "\n".join([
            f"你是 {doc} 的评审角色 {role.name}，审「{unit.key}」。本轮 {rid}；nonce {nonce}。",
            "第一步：用 Read 工具把下面这份任务说明从头读到尾（不要用 offset/limit 截断），"
            "然后严格按它执行；它就是你这一轮的全部指令：",
            prompt_rel,
            f"报告用 Write 工具写到：{out_rel}",
            "不要向任何人提问，也不要等待后续消息。",
        ]) + "\n"

    def rules_fingerprint(self) -> str:
        """规则指纹：覆盖所有会到达评审者或门的东西——本包、表里引用的 brief、门工具、
        注入子代理的技能。任何一处变了，指纹就变。

        按这些文件的 (mtime_ns, size) 缓存：一次 verify 会对每个单元算一遍门绑定，
        每遍都把几百 KB 的规则文件重新读一遍哈希；文件一变签名就变，结论不受缓存影响。
        """
        files: list[Path] = []
        for p in sorted((ROOT / "tools" / "wf").rglob("*.py")):
            if "samples" not in p.parts and p.name != "selftest.py":
                files.append(p)
        for u in self.units.values():
            for role in u.roles:
                files.append(self.root / role.brief)
            for g in u.gates:
                if g.argv:
                    files.append(self.root / g.argv[1])
        skills = ROOT / ".agents" / "skills"
        if skills.is_dir():
            files += sorted(p for p in skills.rglob("*.md"))
        sig = []
        for p in files:
            try:
                st = p.stat()
                sig.append((str(p), st.st_mtime_ns, st.st_size))
            except OSError:
                sig.append((str(p), 0, 0))
        sig_t = tuple(sig)
        if self._fp is not None and sig_t == self._fp_sig:
            return self._fp
        h = hashlib.sha256()
        for p in files:
            if p.is_file():
                h.update(str(p).encode())
                h.update(p.read_bytes())
        self._fp_sig, self._fp = sig_t, h.hexdigest()[:16]
        return self._fp

    def _prompt(self, doc, unit, v: View, role, need, rid, cause, out_path,
                pending_own, notes, nonce, read_paths) -> str:
        cite_ids = [k for k in v.blobs if not k.startswith(f"{unit.key}:") and ":" not in k]
        req = [p for p in v.positions if p.id in set(need)]
        # 自检命令必须带本轮真正用的账本/运行目录。草稿账本、夜间实验账本、隔离复验都走
        # `--ledger tmp/…`，而 preflight 默认读正式账本：不带这两个参数时子代理拿到的是
        # 「⛔ 没有这一轮」，自检恒失败，「写完先自检」这个安全网等于不存在
        # （2026-12-04 夜三个会话逐条实测 exit 2）。路径一律给相对仓库根的形式。
        def _rel(p) -> str:
            try:
                return str(Path(p).resolve().relative_to(self.root.resolve())).replace("\\", "/")
            except (ValueError, OSError):
                return str(p)
        ledger_rel, run_rel = _rel(self.ledger_dir), _rel(self.run_dir)
        lines = [
            f"你是 {doc} 的 {role.name}，审「{unit.key}」（{unit.path}）。工作目录 {self.root}。",
            f"本轮 {rid}；起因：{cause}。",
            "",
            "必读（用 Read 工具从头读到尾，不要用 offset/limit 只读一段；文件长就分段把它读完）：",
        ]
        for n, (path, label) in enumerate(read_paths, 1):
            lines.append(f"{n}. {path} —— {label}")
        lines += [
            "",
            "阅读回执按覆盖率机械核对：任一必读文件覆盖不足 100%，整份报告作废。",
            f"禁读：不要用 Read 打开 {self.run_dir} 下任何 reports/ 里的文件（包括你自己的报告；"
            "要检查报告内容就重新 Write），"
            f"不要读 {self.ledger_dir}，不要读任何历史评审报告；也不要经 shell（grep/find/cat 等）"
            "间接搜索或读取账本、历史报告与 reports/ 目录。"
            "全仓库搜索时把它们排除掉，例如 `grep -rn 模式 . | grep -v '/reports/\\|ledger'`"
            " 或 `rg -g '!*/reports/*' 模式 .`；这类排除写法不算读取。",
            "你需要的「自己此前在本单元的未决 finding」已经列在下面。",
            "",
            "你要逐条给 verdict 的位置（每个位置一行，一行都不能少；位置 id 原样照抄）：",
        ]
        for p in req:
            lines.append(f"- {p.id}  {p.label[:50]}")
        if unit.note:
            # 单元的约束（位置粒度、门范围、seam 的「只查衔接」）必须对评审者可见：
            # 旧实现里 note 是死字段，评审者只能靠事后拒收猜规则（ruling-4 E-1）。
            lines += ["", f"本单元约束：{unit.note}"]
        if not req:
            lines += ["", "本轮没有必判位置：只写你新发现的 finding（位置用真实位置 id）；"
                      "没有发现就在 Findings 下写一行「（无）」。"]
        lines += ["", "可引用的上游条目（verdict 行的「依据」与「对照」只能用这些 id）："]
        for k in cite_ids:
            lines.append(f"- {k}")
        for ik in unit.inputs:
            iu = self.unit_for(doc, ik)
            iids = [x for x in v.blobs if x.startswith(f"{ik}:") and not x.endswith("__unit__")]
            if iids:
                lines.append(f"  上游 {ik} 的位置也可引用（写成 `{ik}:§N.M`）：")
                lines += [f"  - {x}" for x in sorted(iids)[:20]]
        # need 里可能含条目位置（如 scope#ML-1，不在 v.positions 里）：不能只取 req，
        # 否则条目位置的未决 finding 会掉进 out_scope，提示反过来要求评审者「不要写 RESOLVED」。
        need_set = set(need)
        in_scope = [f for f in pending_own if f["location"] in need_set]
        out_scope = [f for f in pending_own if f["location"] not in need_set]
        # 未决 finding 给全文（主张 + 最小修法）。以前截到 60 字，评审者要判断「修没修好」
        # 就得回头翻自己上一轮的报告——那又触犯禁读集，整份作废。
        def _pending(f, with_note=True):
            t = f"- {f['id']} [{f['level']}] {f['location']} — {f['claim'].strip()}"
            if f.get("fix"):
                t += f"\n  最小修法：{f['fix'].strip()}"
            d = f.get("decision") or {}
            if f.get("by") == "author":
                # 评审者无权替作者撤回：作者的 finding 不给反驳文案、不给撤回骨架。
                t += ("\n  这是作者的 finding：修好了写 RESOLVED（引用修复后的原文），仍成立写 OPEN；"
                      "评审者不能替作者撤回。")
            elif d.get("disposition") == "ADJUDICATE":
                pts = []
                for x in d.get("points") or []:
                    pv = str(x.get("value", ""))
                    pts.append(f"{x.get('kind')}: {pv}" + (
                        f"（rc={x['rc']}）" if x.get("kind") == "cmd" and "rc" in x else ""))
                # 旧文案是「若成立请写 RETRACTED，并引用它作依据」：评审者照做，把命令原文写进
                # 依据，解析器从命令里抽出 finding id 当引用 → 无效；改写成说明文字又过不了
                # 「依据里要有条目 id」。D01 draft outline-ch12 r16 的评审者试了 6 次后放弃。
                t += ("\n  主对话登记的反驳（逐条可核验）：逐条核实，成立就对这条 finding 写 RETRACTED，"
                      "「依据」里至少写一个你据此撤回的条目 id（如它所在的位置），说明文字可以跟在后面；"
                      "不成立就写 OPEN，并在行里说明哪一点不成立：")
                t += ("\n    " + "\n    ".join(pts)) if pts else "（无）"
            elif d.get("disposition") == "FIX":
                t += "\n  主对话已登记 FIX：" + str(d.get("detail", "")).strip()
            dfr = f.get("defer")
            if dfr:
                # 作者亲签的 defer 必须随提示交给提出者：不提的话，诚实的评审者看到问题还在就
                # 继续写 OPEN，位置永远没有有效 verdict，三轮后被 _uncovered_stuck 停下
                # （2026-12-04 模拟器 S16 实测）。defer 后位置照常判，finding 写 OPEN 即可。
                t += (f"\n  作者已签 defer（至 {dfr.get('until', '')}；{dfr.get('consequence', '')}）："
                      "这条不再要求当轮修，对它写一行 OPEN 即可；它所在的位置按其余内容照常判。")
            # P3 是记录级：当轮顺手修掉即可，不必再开确认轮，也就不必劝它写 RESOLVED。
            # 「本轮不重判」组的条目不挂事实行：那一组本来就不要求写 verdict。
            # 作者 defer 的条目也不挂：它的去向上一句刚说过（写 OPEN 即可），再挂一句「位置已变，
            # 写 RESOLVED，不要只给位置 OK」是两条提示打架。
            if (with_note and d.get("disposition") != "ADJUDICATE" and f["level"] != "P3"
                    and not dfr):
                t += self._since_open_note(doc, unit, f["id"], f["location"], v)
            return t
        lines += ["", "你此前在本单元的未决 finding（本轮重判范围内的）。对每一条写一行：已修好写 RESOLVED，"
                  "仍成立写 OPEN；P3 确属误报可写 RETRACTED；P0/P1/P2 不能由你单方面撤回——"
                  "认为原主张不成立，写 OPEN 并在行里说明，等主对话登记反驳（ADJUDICATE）后再 RETRACTED："]
        lines += [_pending(f) for f in in_scope] or ["- （无）"]
        if out_scope:
            # 旧文案叫评审者「对每一条写 OPEN，不要写 RESOLVED」，还说「位置自上次 OPEN 后没变」——
            # 分组的真正依据只是「这个位置本轮不在必判清单里」（如补计数轮不含条目位置），变没变
            # 并未核实；而 OPEN 会把一条已经结清的 finding 重新变成欠账，且此后位置没变、RESOLVED
            # 反而不作数。这些 finding 本轮不需要任何 verdict 行。
            lines += ["", "以下 finding 的位置本轮不重判，不需要为它们写 verdict 行："
                      "已结清过的不要重开；仍成立的，等它们的位置被重判时再处理。"
                      "尤其不要写 OPEN——OPEN 会把已结清的 finding 重新变成欠账："]
            lines += [_pending(f, with_note=False) for f in out_scope]
        if notes:
            lines += ["", "主对话给你的补充说明（只是说明，不是证据）：", notes]
        # 主对话已登记反驳的 finding 用 RETRACTED 骨架，不用 RESOLVED 骨架（位置多半没变）。
        adj_scope = [f for f in in_scope if f.get("by") != "author"
                     and (f.get("decision") or {}).get("disposition") == "ADJUDICATE"]
        # 挂着本角色未决阻断级 finding 的位置：模板不给 <OK|OPEN>（那一行注定不作数），改为一行说明。
        tpl = report.template(nonce, [p.id for p in req],
                              cite_ids[:2] or ["<上游条目>"],
                              req[0].id if req else "位置",
                              [(f["id"], f["location"]) for f in in_scope if f not in adj_scope],
                              retract=[(f["id"], f["location"]) for f in adj_scope],
                              no_ok=sorted({f["location"] for f in in_scope if f["level"] != "P3"}))
        lines += [
            "",
            "报告格式（照这个结构写，把每个尖括号换成实际内容；没有发现就在 Findings 下写一行「（无）」）：",
            tpl.rstrip("\n"),
            "",
            "规则：",
            "本轮的输出格式以本提示末尾的模板为准；brief 里的「固定输出头」「缺一即无效」是旧格式，"
            "不适用于本轮。",
            "所有 verdict（OK / OPEN / RESOLVED / RETRACTED）都必须写在 `## Verdicts` 下；"
            "另开「此前 finding 处置」之类的小节会被整份拒收。",
            "- Findings 每条以 [P0]…[P3] 开头；P0/P1 必须写「依据: <上游条目>」。",
            "- Verdicts 里 OK 行必须写明你对照了哪些上游条目；OPEN 行对应 Findings 里同一位置的发现。",
            "- OPEN 行必须写「依据: …」或以 `F-` 开头的 finding id；"
            "「见 Findings 的 [P2…]」之类不算依据，该行不作数（位置保持未覆盖）。",
            "- 一条 finding 一行、主张一句话；同一位置的同类问题合并成一条。",
            "- 级别判据（P0–P3，唯一判据；brief 里的 HARD 按 P1、SHOULD 按 P2 计）：",
            "  P0 事实/契约错误：与 Minix3 C 行为、已冻结设计契约或源码锚点矛盾，或漏掉契约要求的内容"
            "（P0-fact / P0-code-bug / P0-design-deviation / P0-design-missing / P0-design-wrong /"
            " P0-test-missing 六类）。风格、结构、措辞、偏好不得判 P0。",
            "  P1 本步阻断：不是事实错误，但违反本步 L0/L1 的 MUST（must-items.tsv 中有 check 的条目）、"
            "违反本步契约（scope/大纲/主线承诺未兑现），或命中该角色 brief 的 HARD 判据"
            "（读者读不下去、构件功能违规、中文直译/生造词、参考手册化、三架构未点明"
            "「实现各异、语义同一」等）。",
            "  P2 应修：有明确修法、影响质量或读者体验，但不违反 MUST/契约、不改变事实正确性、"
            "也不构成「读不下去」。P2 与 P1 一样当轮修完（阻断级），优先级低于 P1。",
            "  P3 记录级：措辞、括注、指路、格式这类不改变事实正确性、也不构成「读不下去」的问题；"
            "当轮顺手修。P3 不打断洁净轮计数，但未清 P3 仍不能收敛。",
            "- P0/P1/P2 都是阻断级、必须当轮修完：有阻断级 finding 的位置，除写 finding 外，"
            "还要对该位置写 OPEN。**P3 是记录级，位置照常给 OK**：发现 P3 照常写 [P3]，"
            "但不要因为它把位置写成 OPEN——P3 不决定位置过不过，当轮顺手修掉即可。",
            "- 收敛要求连续两轮没有 P0/P1/P2，且最后一轮覆盖本单元的全部位置。每一轮都是在当前"
            "内容上重新判一遍：某位置确实无误就给 OK 并写依据；找出 P0/P1/P2 照常写 finding、"
            "对该位置存 OPEN——**不要因为「上一轮已经通过」而降级或略过**。"
            "P3 不打断洁净轮计数，但未清 P3 仍不能收敛。",
            "- RESOLVED 行必须用双引号引用修复后的原文片段（至少 8 个非空白字符）。"
            "RETRACTED 只用于两种情况：P3 的自我更正，和主对话已登记反驳（ADJUDICATE）的 finding；"
            "其余 P0/P1/P2 写 RETRACTED 不作数（该行无效，位置保持未覆盖）。"
            "RETRACTED 行必须写「依据: …」（证明你原来的主张不成立的那条证据），"
            "且「依据」里至少要有一个可引用的条目 id（位置 id 或上游条目）——只写说明文字会被判格式错误。",
            "- RESOLVED 的引文必须逐字取自**该 finding 自己的位置**的当前文本（位置 id 中 `#` "
            "之后的那一项），且在该位置内唯一；不能引用别的位置来结掉本位置的 finding。"
            "若修复方式是删句/移句，引用该位置里修复后仍然存在的唯一原文即可。",
            "- **无需改动的 finding 写 OPEN，不要写 RESOLVED**：RESOLVED 要求该位置"
            "自上次 OPEN 之后变过（有修复提交或内容变化）；位置没变时 RESOLVED 不作数"
            "（该行无效，finding 仍未决）。P3 确属误报时可以改写 RETRACTED。",
            "- brief 要求的角色探针/自评行写在 `## Findings` 下：无级别、以「短标签:」开头"
            "（如 `未读懂处:`、`可删句:`、`回读:`、`结构判定:`）的行一律当 note，不产生 finding。"
            "**需要修改的问题必须另写成带 [P0]–[P3] 的 finding 行**——写进探针行里不会被处理。"
            "`## Verdicts` 下只能有列表项，散文行会被整份拒收。",
            "- `DISPATCH-ID` 必须逐字照抄模板里的 nonce（含末位）；抄错一位整份报告作废。",
            f"- 先落盘再补全：进会话后**先用 Write** 写一份报告骨架（骨架里**不要**预填 OK，"
            f"也**不要**写 `{report.END_MARKER}`），全部核实写完后再用 Edit 填完并把最后一行写成 "
            f"`{report.END_MARKER}`。没有这个结束标记，工具会把报告当未写完的草稿拒收。"
            "报告只用 Write/Edit 工具修改，不要用 shell 或 python 脚本改写报告文件。",
            "- 读材料要省：必读集按上面的要求读全；其余材料（Rust/C 源码等）先 grep 定位，"
            "再用 Read 的 offset/limit 只读需要核实的范围，不要整文件倾倒、不要重复读同一段。"
            "核实主张所需的范围要读够。",
            f"- 写完报告先自检：运行 `python3 -m tools.wf --ledger {ledger_rel} --runs {run_rel} "
            f"preflight --round {rid} --role {role.name}`，"
            "它用与登记时完全相同的规则报告哪里会被作废/判无效（必读没读全的行段、禁读、"
            "引文与引用问题）；按提示改到它说可以再结束。不要自己写脚本去调解析器。",
            "- 判断只看一手材料：被审对象、上游产物、它们锚点指向的源码。不要照抄示例行。",
            "",
            f"写报告：用 Write 工具把报告写到 {out_path}（相对仓库根："
            f"{Path(out_path).relative_to(self.root) if Path(out_path).is_absolute() else out_path}），"
            "报告必须完整；写完后用一两句话结束。",
        ]
        return "\n".join(lines) + "\n"

    def _nonce_for(self, rid: str) -> str:
        for e in self.events():
            if e["kind"] == "round" and e.get("round_id") == rid:
                return e["nonce"]
        return ""

    # -- result -------------------------------------------------------------
    def round_event(self, round_id: str) -> dict:
        for e in self.events():
            if e["kind"] == "round" and e.get("round_id") == round_id:
                return e
        raise EngineError(f"没有这一轮：{round_id}")

    @staticmethod
    def _first_user_text(sess) -> str:
        """子代理的首条 user 消息。opencode 会在首条 user 消息前注入固定一行 harness 前缀；
        只对白名单里的字面前缀做一次剥离，剥完后必须与工具生成的文本逐字全等。
        多一个字符、重复前缀、换别的前缀，或正文有任何差异，一律仍判 VOID。"""
        actual = sess.first_prompt.strip()
        pfx = (sess.injected_prefix or "").strip()
        if pfx and pfx in harness.KNOWN_SUBAGENT_PREFIXES and actual.startswith(pfx):
            rest = actual.removeprefix(pfx)
            if rest.startswith("\r\n"):
                rest = rest[2:]
            elif rest.startswith("\n"):
                rest = rest[1:]
            actual = rest
        return actual

    def _report_file(self, ev: dict, plan: dict, role: str, report_path: str) -> Path:
        want_out = plan["prompts"][role]["out"]
        rp = Path(report_path)
        rp = rp if rp.is_absolute() else self.root / rp
        if str(rp.resolve()) != str((self.root / want_out).resolve()):
            raise EngineError(f"报告路径须是本轮指定的输出 {want_out}")
        if not rp.is_file():
            raise EngineError(f"报告不存在：{rp}")
        return rp

    def _evaluate(self, round_id: str, role: str, report_path: str,
                  session_id: str) -> dict:
        """对一份报告做登记时的全部核对，但不写账本。`result` 登记它的结果，
        `preflight` 把它原样交给评审者自检——两处用同一套规则，不存在「自检能过、登记作废」。

        作废分两类：
        · 整份作废（void）：首条消息不符、后续 user 消息、报告不是该会话写出来的、必读没读全、
          读禁读集、模型档位、规则/内容在轮中变了、nonce/节结构不对、有解析不了的行、
          **有 finding 被丢弃**（丢掉的 finding 可能挡着一次假通过，不能只作废那一行）。
        · 行级无效（line_invalid）：verdict 行自身的证据不成立——引用解析不了、RESOLVED 的引文/
          位置/身份不对、位置不是本单元的。这一行不计覆盖，位置保持未覆盖；其余行照常登记。
          以前这里整份作废：账本里 45 份（1.1 亿 input token）报告只因一行引文/引用写错就被扔掉重跑。
        """
        ev = self.round_event(round_id)
        if role not in ev["roles"]:
            raise EngineError(f"{role} 不在本轮角色里")
        plan_bytes = ((self.root / ev["plan_path"]).read_bytes()
                      if ev.get("plan_path") else b"")
        plan = json.loads(plan_bytes.decode("utf-8")) if plan_bytes else None
        if plan is None:
            raise EngineError("缺 plan.json")
        rp = self._report_file(ev, plan, role, report_path)
        report_bytes = rp.read_bytes()
        sess = self.hy.load_session(session_id)
        if sess is None:
            raise EngineError(f"会话库里查无该 session：{session_id}")
        reasons: list[str] = []
        # a 首条消息逐字等于工具生成的文本；之后没有非合成的 user 消息。
        # 新轮（账本里有 bootstrap_shas）：首条消息是几十字的引子，完整任务说明由读回执保证
        # 「逐行读到且就是账本记下的那一份」。旧轮：首条消息就是整份提示。
        boot_sha = (ev.get("bootstrap_shas") or {}).get(role)
        if boot_sha:
            boot = plan["prompts"][role].get("bootstrap") or ""
            if hashlib.sha256(boot.encode("utf-8")).hexdigest() != boot_sha:
                reasons.append("plan 里的引子与账本记下的哈希不符")
            if self._first_user_text(sess) != boot.strip():
                reasons.append("首条 user 消息与工具生成的引子不一致"
                               "（逐字照抄 next 给出的 bootstrap，不加不减一个字符）")
        else:
            prompt_text = (self.root / plan["prompts"][role]["path"]).read_text(encoding="utf-8")
            want_prompt = (ev.get("prompt_shas") or {}).get(role)
            if want_prompt and hashlib.sha256(prompt_text.encode("utf-8")).hexdigest() != want_prompt:
                reasons.append("提示文件在本轮开始后变了（内容与账本记下的哈希不符）")
            if self._first_user_text(sess) != prompt_text.strip():
                reasons.append("首条 user 消息与工具生成的提示不一致")
        if ev.get("plan_sha") and hashlib.sha256(plan_bytes).hexdigest() != ev["plan_sha"]:
            reasons.append("plan.json 在本轮开始后变了（内容与账本记下的哈希不符）")
        if sess.later_user_messages:
            reasons.append(f"首条之后有 {len(sess.later_user_messages)} 条非合成 user 消息")
        # b 子代理、晚于 plan、一个 session 只登记一份
        if not sess.is_subagent:
            reasons.append("不是子代理会话")
        if sess.started_ms < ev["at_ms"] - 5_000:
            reasons.append("会话早于本轮 plan")
        for e in self.events():
            # 同一 session 只允许一份**有效**登记：改判后的重试（同一份报告、同一轮、
            # 同一角色）允许覆盖旧的 void 登记；两轮各用一次同一 session 仍然被拦。
            if (e["kind"] == "dispatch" and e.get("session") == sess.id
                    and not (e.get("void") and e.get("round_id") == round_id
                             and e.get("role") == role)):
                reasons.append("该 session 已登记过另一份报告")
        # c 规则在轮中没变；必读全读到且读到的就是 plan 记下的内容；禁读集一次没碰
        if plan.get("rules") and plan["rules"] != self.rules_fingerprint():
            reasons.append("规则在本轮开始后变了（规则指纹不符）——这一轮的通过作废，finding 保留")
        reads, gaps, rr = self._read_receipt(ev, plan, role, sess)
        reasons += rr
        forbidden = self._forbidden_reads(sess, str(rp))
        if forbidden:
            reasons.append("读了禁读集：" + "; ".join(forbidden[:3]))
        # d 模型档位：按子代理派发时刻两侧的档位比较（作者事后换模型不影响已派发的评审）
        tier = self._tier_ok(sess, getattr(sess, "started_ms", None))
        if tier is not None and not tier[0]:
            reasons.append(tier[1])
        # e 报告内容必须就是该会话自己写出来的东西
        content_ok, content_why = self._report_content_ok(sess, rp, report_bytes)
        if not content_ok:
            reasons.append(content_why)
        # 结束标记：最后一行必须是 report.END_MARKER。没有它 = 子代理还没干完，
        # 报告只是中途落盘的骨架/草稿。scope r16 就是这样被主线程在 02:57:03 登记的
        # （报告 02:56:15 落盘，子代理到 03:19:47 仍在调工具）。
        # 这条不是内容判据，是「这份文件是不是终稿」的判据：修不了「骨架写得像终稿」，
        # 但能挡住「把草稿当终稿」。
        if not report.has_end_marker(report_bytes.decode("utf-8", errors="replace")):
            reasons.append(
                f"{SKELETON_REASON}：子代理还没写完（或漏了结束标记）。"
                "等它真正结束再登记；不要拿中途落盘的骨架当终稿")
        # f 解析与逐行核对
        text = report_bytes.decode("utf-8")
        rep, perrs = report.parse_partial(text, ev["nonce"])
        prepared = self._prepare_report(ev, plan, role, rep)
        reasons += prepared["invalid"]
        if perrs:
            # P11 的反面：解析不了的行不能静默留在 unparsed 里继续算通过；
            # 整份作废，报告原文与 unparsed 都入账，复审者按模板重写。
            reasons.append(f"报告有 {len(perrs)} 行无法解析：{perrs[0][:80]}")
        reasons += self._must_gaps(ev, role, rep.notes, prepared["findings"])
        return {"void": bool(reasons), "reasons": reasons, "unparsed": perrs,
                "invalid_lines": prepared["line_invalid"], "notes": rep.notes,
                "findings": prepared["findings"], "verdicts": prepared["verdicts"],
                "reads": reads, "gaps": gaps, "forbidden": forbidden,
                "tier": tier, "session": sess, "report_sha": hashlib.sha256(report_bytes).hexdigest(),
                "report": str(rp.relative_to(self.root)), "_prepared": prepared}

    def _must_gaps(self, ev: dict, role: str, notes: list[str],
                   findings: list[dict]) -> list[str]:
        """MUST 报告合同（must-items.tsv 的 report 行）与 CE 八行的核对。

        `result` 与 `preflight` 都走这条路径：评审者结束前跑 preflight 就能看到
        「缺哪条 MUST 探针 / CE 行」，而不是登记时被整份作废（ruling-4 C-2/C-3）。
        """
        from . import must
        unit = self.unit_for(ev["doc"], ev["unit"])
        codeset = self._code_set(ev["doc"], unit)[0] if unit.kind == "design" else None
        return must.contract_gaps(ev["unit"], role, notes, findings,
                                  units=self.units, codeset=codeset, root=self.root)

    @_stamps_converged
    def result(self, round_id: str, role: str, report_path: str, session_id: str = "") -> dict:
        ev = self.round_event(round_id)
        if not session_id:
            # 主对话不必知道子会话的 id：按「首条消息与本轮引子逐字一致」找。
            # 账本里 15 份报告因「会话身份/重复」作废，多数是手填错了 id。
            session_id = self._find_session(ev, role)
        r = self._evaluate(round_id, role, report_path, session_id)
        sess, prepared, void = r["session"], r["_prepared"], r["void"]
        d = ledger.append(
            self.ledger_dir, "dispatch", round_id=round_id, doc=ev["doc"],
            unit=ev["unit"], role=role, session=sess.id, source=sess.source,
            report=r["report"], report_sha=r["report_sha"],
            models=sess.models, tokens=[sess.tokens_in, sess.tokens_out],
            reads=r["reads"], void=void, reasons=r["reasons"],
            invalid_lines=r["invalid_lines"],
            unparsed=r["unparsed"], notes=r["notes"], findings=prepared["findings"],
            verdicts=prepared["verdicts"])
        # 作废派发：finding 照收（OPEN 保留），它的 OK / RESOLVED 不计入覆盖（P11：真工作不丢）。
        # 骨架除外：没有结束标记的报告是子代理还没写完的草稿，它的「finding」是占位行
        # （`[P2] §1.1 — （待填）`），不是评审结论。照收的话，占位行成了未决阻断项，下一轮提示
        # 把它列成「你此前的未决 finding」——提出者认不出来、也撤不掉，最后只能交作者
        # （2026-12-04 D01 草稿账本 outline-ch12 r14→r16）。骨架的内容只留在派发记录里备查。
        if not is_skeleton_dispatch(d):
            for fe in prepared["finding_events"]:
                ledger.append(self.ledger_dir, "finding", dispatch=d["seq"], **fe)
            for ve in prepared["verdict_events"]:
                ledger.append(self.ledger_dir, "verdict", dispatch=d["seq"], void=void, **ve)
        return {"void": void, "reasons": r["reasons"], "unparsed": r["unparsed"],
                "invalid_lines": r["invalid_lines"], "skipped": prepared["skipped"],
                "findings": prepared["findings"], "verdicts": prepared["verdicts"],
                "reads": r["reads"], "seq": d["seq"]}

    def _read_receipt(self, ev: dict, plan: dict, role: str, sess) -> tuple[dict, dict, list[str]]:
        """必读文件全量读到，且读到的内容等于本轮 plan 记下的内容。

        返回 (每文件覆盖率, 每文件没读到的行段, 作废原因)。行段给 preflight 用：
        评审者据此补读，而不是写完上千万 token 的报告后才被作废。
        """
        reads: dict[str, float] = {}
        gaps: dict[str, list[tuple[int, int]]] = {}
        reasons: list[str] = []
        for path, want_sha in ((plan.get("read_shas") or {}).get(role) or {}).items():
            fp = self.root / path
            if not fp.is_file():
                reasons.append(f"必读文件不存在：{path}")
                continue
            fdata = fp.read_bytes()
            if want_sha and hashlib.sha256(fdata).hexdigest() != want_sha:
                reasons.append(f"{path} 在本轮开始后变了（内容与 plan 记下的不符）")
                continue
            lines = fdata.decode("utf-8", errors="replace").split("\n")
            ranges = self.hy.covered_ranges(sess.calls, str(fp), lines, root=self.root)
            # 分子/分母都只数内容行：不同 harness 对文件末尾空行的处理不同
            # （opencode 的 Read 输出不编号尾部空行），把尾部空串计入分母会让 59/60 永远差一行。
            n_content = len(lines) - (1 if lines and lines[-1] == "" else 0)
            frac = self.hy.covered_fraction(ranges, 1, max(1, n_content))
            reads[path] = round(frac, 3)
            if frac < 1.0:
                gaps[path] = uncovered_ranges(ranges, 1, max(1, n_content))
                reasons.append(f"没有完整读到 {path}（覆盖 {frac:.1%}；没读到的行段："
                               + format_ranges(gaps[path]) + "）")
        return reads, gaps, reasons

    # reports/ 下的路径片段：允许 $PWD/、~/、相对、绝对、字符串拼接前缀
    _REPORT_TOKEN = re.compile(
        r"[A-Za-z0-9_$~.+/\\-]*?/reports/[A-Za-z0-9_$~.+/\\*?\[\]{}-]*"
        r"|(?:^|[\s'\"=$(])reports/[A-Za-z0-9_$~./*?{}\[\]-]+")
    _REPORT_WILDCARD = re.compile(r"[*?{}][^\s'\";|&]*?/reports/")
    # grep -nH / rg 式输出：路径在前、行号与内容在后
    _REPORT_GREP_LINE = re.compile(
        r"(?m)^\s*(?:\x1b\[[0-9;]*m)*(\S*/reports/[A-Za-z0-9_.-]+\.md):(\d+)?(?::|\s*$)(.*)$")

    def _same_report(self, tok: str, own: str) -> bool:
        """引用的是不是评审者自己的报告文件。

        评审者自检自己的报告是鼓励的行为，写法很多：绝对路径、相对路径、`$PWD/…`、
        Python 里 `root + '/tmp/…'`。旧检测器把后两种判成「读别人的报告」，
        两份合计 2500 万 input token 的评审因此作废。
        """
        t = tok.strip().strip("'\"`,;:()")
        for pre in ("$PWD/", "${PWD}/", "PWD/", "~/", "$HOME/"):
            if t.startswith(pre):
                t = t[len(pre):]
                break
        if t.startswith("./"):
            t = t[2:]
        if "*" in t or "?" in t or "{" in t or t.endswith("/"):
            return False                      # 通配或目录：可能读到别人的报告
        if os.path.isabs(t):
            if os.path.realpath(t) == own:
                return True
        elif os.path.realpath(os.path.join(self.root, t)) == own:
            return True
        return own.endswith("/" + t.lstrip("/"))   # 字符串拼接：`root + '/tmp/…/reports/x.md'`

    @staticmethod
    def _output_is_ledger(text: str) -> bool:
        # 允许 Read 工具的行号前缀（`   1\t{…}`、`1: {…}`）
        return bool(re.search(r'(?m)^\s*(?:\d+[\t:→]\s*)?\{\s*"seq"\s*:\s*\d+\s*,\s*"at"\s*:\s*"',
                              text or ""))

    @staticmethod
    def _output_is_report(text: str) -> bool:
        return bool(re.search(r"(?m)^DISPATCH-ID: [0-9a-f]{8,32}\s*$", text or ""))

    def _forbidden_reads(self, sess, own_report: str) -> list[str]:
        """禁读集：本轮与历史评审报告、账本。自己的报告输出路径不算。

        判「读了」看三样东西：工具入参里的路径、shell 命令里的路径片段、以及**工具输出**——
        命令里只有目录（`cd …/reports && grep … x.md`）时，输出里的报告行/账本行才是证据。
        `echo "=== ledger/C/history ==="` 这种标签文字不再算：旧规则把任何 ` ledger/` 字样
        都当成访问账本，而现行账本目录叫 `ledger-exp-…`，那条规则对真读一次也拦不住。
        """
        hits: list[str] = []
        own = str(Path(own_report).resolve())
        ledger_abs = str(Path(self.ledger_dir).resolve())
        for c in sess.calls:
            blob = " ".join(x for x in (c.path or "", c.command or "") if x)
            # Read/Grep 工具直接打开账本文件（草稿账本常写成相对路径 `tmp/x/ledger/events.jsonl`，
            # 下面的路径正则只认得出正式账本与带 wf/ 前缀的目录）
            if c.path:
                real = os.path.realpath(c.path if os.path.isabs(c.path)
                                        else os.path.join(self.root, c.path))
                if real == ledger_abs or real.startswith(ledger_abs + os.sep):
                    hits.append("读取账本文件：" + str(c.path)[-80:])
            # 排除模式的区间按命令串算；blob 里命令串前面还拼了工具入参路径，要错开。
            off = len(c.path or "") + (1 if c.path and c.command else 0)
            excl = [(s + off, e + off) for s, e in _exclusion_spans(c.command or "")]

            def excluded(a: int, b: int) -> bool:
                return any(s <= a and b <= e for s, e in excl)

            mentions_own = False
            for m in self._REPORT_TOKEN.finditer(blob):
                if excluded(*m.span()):
                    continue                  # `grep -v "a\|/reports/\|b"`：在排除报告
                t = m.group(0).strip()
                if t.endswith("/"):
                    continue                  # 只是目录（`ls …/reports/` 列文件名，不是读内容）
                if "*" in t or "?" in t or "{" in t:
                    continue                  # 通配片段交给下面带「排除模式」判断的规则
                if self._same_report(t, own):
                    mentions_own = True
                else:
                    hits.append("访问了别的评审报告：" + t[:90])
            for m in self._REPORT_WILDCARD.finditer(blob):
                if excluded(*m.span()):
                    continue                  # `-not -path '*/reports/*'`：在排除报告
                hits.append("用通配符批量读取评审报告：" + m.group(0)[:80])
            for m in self._REPORT_GREP_LINE.finditer(c.output or ""):
                if not self._same_report(m.group(1), own):
                    hits.append("命令输出里带了别的评审报告的内容：" + m.group(1)[-70:])
                    break
            if (c.tool == "bash" and not mentions_own and self._output_is_report(c.output)
                    and re.search(r"(?:^|[\s/'\"])reports(?:/|[\s&|;)]|$)", blob)):
                hits.append("经 shell 读取了未指名的评审报告：" + blob[:80])
            if any(not excluded(*m.span())
                   for pat in (re.escape(ledger_abs),
                               r"(?:^|[\s'\"=])(?:\./)?rewrite-notes/meta/wf/ledger",
                               r"wf/ledger(?!\.py)[-\w]*(?:/|$|[\s'\";&)])")
                   for m in re.finditer(pat, blob)):
                # `tools/wf/ledger.py` 是工具源码，不是账本数据；账本目录是 `wf/ledger-…/`
                # preflight/dispatch-check 等只读 wf 子命令会带 --ledger；它们是 README
                # 要求的自检路径，不算“读禁读集”。真正读账本文件的行为由上面的 realpath
                # 检查与“输出里出现了账本事件行”兜住。
                subs = _wf_subcommands(c.command or "")
                if not (subs and all(x in WF_READ_ONLY for x in subs)):
                    hits.append("访问账本路径：" + blob[:80])
            if (c.tool == "bash" and not mentions_own
                    and any(x in WF_WRITES for x in _wf_subcommands(c.command or ""))):
                # 评审者自己跑 decide/plan/result/author：等于自己给自己登记反驳、再在下一轮撤回，
                # 正好绕过「阻断级 finding 不能单方面撤回」。哪怕命令里没出现账本路径（走默认账本）也算。
                hits.append("运行了会写账本的 wf 子命令：" + (c.command or "")[-90:])
            if self._output_is_ledger(c.output):
                hits.append("工具输出里出现了账本事件行")
        return hits

    def _tier_ok(self, sess, at_ms: int | None = None):
        """评审子代理的模型不得低于评审档位。

        旧规则（WF-ADR-B7，provisional）要求「与主对话同档」并按模型名整串比较，带来两类误杀：
        同一个模型的不同供应商标写被判成不同档；作者让主对话用 GLM-5.4、评审用 deepseek flash 时
        所有派发都会作废。现行判据只看子代理自己的档位类别：**已知的低档/免费档一律拒绝**
        （economy、eco、free、mini、lite），其余放行。主对话用什么模型与评审质量无关。
        查不到子代理模型时仍判不同档（fail-closed）。
        """
        if not sess.parent_id:
            return None
        sub_model = (self.hy.first_model(sess.id) if hasattr(self.hy, "first_model") else "") \
            or (self.hy.latest_model(sess.id) if hasattr(self.hy, "latest_model") else "") \
            or (max(sess.models.items(), key=lambda kv: kv[1])[0] if sess.models else "")
        if not sub_model:
            return (False, "会话库里查不到该子代理的模型")
        if self.draft:
            return (True, "")            # 草稿账本：模型档位不限（它的收敛不是完成证据）
        low = model_tier(sub_model)
        if low:
            return (False, f"子代理模型 {sub_model} 属于{low}档，不能做正式评审"
                           "（换非低配档位的模型重派；草稿账本不限档位）")
        return (True, "")

    def _report_content_ok(self, sess, report_path, report_bytes: bytes) -> tuple[bool, str]:
        """磁盘上的报告是否就是该 session 自己写出来的东西。

        1) 按时间序重放它对该文件的全部 Write / Edit（Edit 用会话库里记下的 old→new 原文替换），
           结果等于磁盘内容（忽略行尾空白、末尾换行、不换行空格）→ 直接通过。
        2) 否则（评审者用 shell/python 改过自己的报告、没有 Write 记录、Edit 缺被替换的原文）
           退回整行出处核对：磁盘上**每一行**内容行都必须作为完整的一行出自该会话自己写出的
           文本，且该会话用 Edit 删掉的行不得在磁盘上复活。
        旧实现只核对 ≥30 字符的行，而 `- fact#F1 OK — scope#ML-1` 只有 25 个字符：
        主对话把它从 OPEN 改成 OK、再删掉 finding 行，登记照常通过（夹具上已复现）。
        """
        text = report_bytes.decode("utf-8", errors="replace")
        ops = sess.report_ops(str(report_path), root=self.root)
        final = self._replay_ops(ops)
        if final is not None:
            if _norm_ws(final) == _norm_ws(text):
                return True, ""
            # Write/Edit 重放已有确定结果却与磁盘不符：不再退回 _report_from_session
            # （否则外部删掉一条 [P1] 行或把磁盘回滚到第一次 Write 的骨架都会通过）。
            # 只有会话在最后一次 Write/Edit 之后确实用 bash 碰过报告文件才走退路。
            last_idx = max((i for i, c in enumerate(sess.calls) if c is ops[-1]), default=-1)
            rp_name = Path(report_path).name
            bash_touched = any(c.tool == "bash" and rp_name in (c.command or "")
                               for c in sess.calls[last_idx + 1:])
            if not bash_touched:
                return False, ("报告内容与该 session 的 Write/Edit 结果不一致"
                               "（磁盘上的报告有会话之外的改动）")
        if self._report_from_session(sess, report_bytes):
            return True, ""
        if final is not None:
            return False, ("报告内容与该 session 的 Write/Edit 结果不一致，且有内容行不出自该会话的"
                           "工具输入/输出（磁盘上的报告有会话之外的改动）")
        return False, "报告内容不是该 session 产出的（有内容行不出自该会话的工具输入/输出）"

    @staticmethod
    def _replay_ops(ops) -> str | None:
        """从最后一次 Write 起、按序应用其后的 Edit。并列顺序不确定时做小规模回溯。"""
        writes = [i for i, c in enumerate(ops) if c.tool == "write"]
        if not writes:
            return None
        start = writes[-1]
        cur = ops[start].content or ""
        rest = [c for c in ops[start + 1:]
                if c.tool == "edit" and c.status in (None, "completed")]
        budget = [20000]

        def go(text: str, rem: list):
            if not rem:
                return text
            if budget[0] <= 0:
                return None
            for k, c in enumerate(rem):
                if not c.old or c.old not in text:
                    continue
                budget[0] -= 1
                got = go(text.replace(c.old, c.content or "", -1 if c.replace_all else 1),
                         rem[:k] + rem[k + 1:])
                if got is not None:
                    return got
            return None

        return go(cur, rest)

    @staticmethod
    def _report_from_session(sess, report_bytes: bytes) -> bool:
        """退路：磁盘上每一行内容行，都必须作为**完整的一行**出现在该会话自己写出的文本里
        （Write 的全文、Edit 的新文本、shell 命令的正文）。

        以前允许「从会话读到的材料里拼片段」，那太弱：把 OPEN 改成 OK 的短行
        （`- fact#F1 OK — scope#ML-1`）恰好能由同一份报告里别的行拼出来（夹具上验证过）。
        「骨架 + Edit 补全」的行从来不会作为整行出现，但那种流程由重放核对，走不到这里。
        """
        text = report_bytes.decode("utf-8", errors="replace")
        own_lines: set[str] = set()
        kept: set[str] = set()
        for c in sess.calls:
            src = c.content if c.tool in ("write", "edit") else (
                c.command if c.tool == "bash" else None)
            if not src:
                continue
            ls = {x.strip() for x in src.splitlines() if x.strip()}
            own_lines |= ls
            if c.tool in ("write", "edit"):
                kept |= ls
        lines = [ln.strip() for ln in text.splitlines()
                 if ln.strip() and not ln.strip().startswith("DISPATCH-ID:")
                 and ln.strip() not in ("## Findings", "## Verdicts")]
        if not lines:
            return False
        for ln in lines:
            if ln not in own_lines:
                return False
        # 会话用 Edit 明确删掉/改掉的行，不能在磁盘上原样出现（骨架行被 Edit 改成 OPEN，
        # 事后又被改回 OK：骨架行本身出自会话，单看「整行出处」拦不住）。
        for c in sess.calls:
            if c.tool == "edit" and c.old:
                for ln in c.old.splitlines():
                    ln = ln.strip()
                    if len(ln) >= 12 and ln in lines and ln not in kept:
                        return False
        return True

    def _seam_coords(self, doc: str, key: str, text: str) -> bool:
        """C1.7：接缝发现/零发现路径必须给出两个真实存在的节坐标。"""
        v = self.view(doc, key)
        ids = set(v.entries) | {p.id for p in v.positions}
        found = re.findall(r"(?:§|Ch)(\d+(?:\.\d+)?)", text)
        good = {f"§{x}" for x in found if f"§{x}" in ids}
        return len(good) >= 2

    def _prepare_report(self, ev, plan, role, rep) -> dict:
        """把解析成功的行登记为 finding 与 verdict 事件；不合法的行留在 invalid 里。"""
        unit_key = ev["unit"]
        pos_blobs = {f"{unit_key}:{p['id']}": p["blob"] for p in plan["positions"]}
        if plan.get("unit_blob"):
            pos_blobs[f"{unit_key}:__unit__"] = plan["unit_blob"]
        entries = plan["entries"]
        invalid: list[str] = []            # 整份作废类：有 finding 被丢弃
        line_invalid: list[str] = []       # 行级无效：这一行不计覆盖，其余照常登记
        findings: list[dict] = []
        verdicts: list[dict] = []
        finding_events: list[dict] = []
        verdict_events: list[dict] = []

        strict = bool(self.unit_for(ev["doc"], unit_key).strict_revalidate)
        unit_obj = self.unit_for(ev["doc"], unit_key)
        known_ids = sorted(
            [k.split(":", 1)[1] for k in pos_blobs
             if k.startswith(f"{unit_key}:") and not k.endswith(":__unit__")] + list(entries),
            key=len, reverse=True)
        # 该位置上「提出者自己还没结掉」的阻断级 finding（含作者退回的）。
        # 提出者对这种位置写 OK 不作数：要么 RESOLVED / RETRACTED（带证据），要么继续 OPEN。
        mine_key = "author" if role == "author" else role
        open_blocking_here: dict[tuple[str, str], list[str]] = {}
        owed = self.verify(ev["doc"], unit_key)["open_blocking"]
        for f in owed:
            for who in {f["by"], "author"} if f["by"] == "author" else {f["by"]}:
                open_blocking_here.setdefault((who, f["location"]), []).append(f["id"])
        # 漏写的处置行（2026-12-05）：本轮安排给这个角色、它自己还没结掉的阻断级 finding（作者退回的
        # 由本单元每个角色重判），报告里连一行都没写。位置级的核对看不出来——同一位置另一条 finding
        # 的 RESOLVED 就让位置「有有效 verdict 行」。只提示、不作废：写出来的行是真工作（P11），
        # 漏掉的那条由 next 点名补判（`_skipped_blocking`）。写错、被判行级无效的行不在此列，另行提示；
        # 不带 finding id 的 OPEN 行（`- 位置 OPEN — 依据: …`）算写了那个位置上每一条的处置。
        planned_here = set(((plan.get("prompts") or {}).get(role) or {}).get("positions") or ())
        unit_role_names = {r.name for r in unit_obj.roles}
        owed_here = [f for f in owed
                     if f["location"] in planned_here
                     and (f["by"] == role or (f["by"] == "author" and role in unit_role_names))]
        open_locs: set[str] = set()

        def known_cites(cites: list[str]) -> set[str] | None:
            return resolve_cites(cites, entries, unit_key, pos_blobs)

        def locate(location: str) -> str | None:
            """位置 id 的容错：去掉包裹的反引号/引号、压空白，再试一次。"""
            cands = [location]
            stripped = location.strip().strip("`'\"“”")
            if stripped != location:
                cands.append(stripped)
            squeezed = re.sub(r"\s+", " ", stripped)
            if squeezed not in cands:
                cands.append(squeezed)
            # 评审报告常把位置的描述一起抄进来（如 "§2.2 构造侧与接收侧共同字段"）；
            # 若整串不是已知位置，取开头的 §N.M 再试一次。
            m = re.match(r"^(§\d+(?:\.\d+)*)\s+\S", squeezed)
            if m and m.group(1) not in cands:
                cands.append(m.group(1))
            # `Ch4.4`、`Ch3.2` 是评审者对 §4.4、§3.2 的习惯写法
            mc = re.match(r"^[Cc]h(\d+(?:\.\d+)*)\.?\s*$", squeezed)
            if mc and f"§{mc.group(1)}" not in cands:
                cands.append(f"§{mc.group(1)}")
            # 位置后面带括注或说明（`§3.4（§4、§4.6 同）`）：已知 id 是它的前缀时取最长的。
            # 前缀之后必须是非 id 字符：`§1.5`、`fact#F12`、`scope#ML-10` 不能因为前缀被归到
            # `§1`、`fact#F1`、`scope#ML-1`——那是把 finding/OK 记到别的位置上。
            for kid in known_ids:
                if (squeezed.startswith(kid) and kid not in cands
                        and _id_boundary(squeezed, len(kid))):
                    cands.append(kid)
                    break
            # 评审者只写了 id 的前缀（`§01-design.v4` 对 `§01-design.v4 — 引导交接载荷（…）`）。
            # resolve_cites 早就收这个方向（`k.startswith(x + " — ")`），locate 漏了：
            # r01-06592b5b 的 design-subtraction / test-audit 两份报告因此整份作废
            # （2026-12-04 用当前代码回放仍然复现）。只在唯一命中时收下。
            # known_ids 里位置与条目会有同一个 id 的两份，必须先按集合去重再判「唯一」。
            pref = {k for k in known_ids if k.startswith(squeezed + " — ")}
            if len(pref) == 1:
                only = pref.pop()
                if only not in cands:
                    cands.append(only)
            # 位置字段里混了主张（`F1 括注含构建细节“objcopy …”`）：按与「依据」同一套归一
            # 提取候选（F1→fact#F1），但**只认出现在开头的那个**。整串随便哪里出现都收下会
            # 造成错误归属：`这段与 §F2 的叙述矛盾 — …` 会被记到 F2 上，等于给「把 finding
            # 挂到别的位置」开了一条洗白通道。开头命中还必须唯一（`F3/F4` 两个候选 → 不收）。
            facts, scopes, secs = positions.normalize_citations(squeezed)
            norm = [x for x in (facts | scopes | secs)
                    if f"{unit_key}:{x}" in pos_blobs or x in entries]
            if len(norm) == 1:
                head = re.match(r"^[^\s：:，,。；;]{1,80}", squeezed)
                lead = head.group(0) if head else ""
                x = norm[0]
                # 归一后的 id 是 `fact#F1`，报告开头常只写 `F1`：两种写法都算开头命中。
                # 同样要求边界：`F10 …` 不能因为以 `F1` 开头被记到 fact#F1 上。
                if x not in cands and any(
                        lead == t or (lead.startswith(t) and _id_boundary(lead, len(t)))
                        for t in (x, x.split("#", 1)[-1])):
                    cands.append(x)
            for c in cands:
                if f"{unit_key}:{c}" in pos_blobs or c in entries:
                    return c
            return None

        def deps_for(location: str, cites: list[str]) -> tuple[dict | None, str | None]:
            deps: dict[str, str] = {}
            loc = locate(location)
            if loc is None:
                return None, "location"
            lk = f"{unit_key}:{loc}"
            if strict and f"{unit_key}:__unit__" in pos_blobs:
                deps[f"{unit_key}:__unit__"] = pos_blobs[f"{unit_key}:__unit__"]
            if lk in pos_blobs:
                deps[lk] = pos_blobs[lk]
            else:
                deps[loc] = entries[loc]
            if cites:
                cid_set = known_cites(cites)
                if cid_set is None:
                    return None, "cite"
                for cid in cid_set:
                    if cid in entries:
                        deps[cid] = entries[cid]
                    else:
                        deps[f"{unit_key}:{cid}"] = pos_blobs[f"{unit_key}:{cid}"]
            for ck_, bl in code_set.items():
                deps[ck_] = bl
            return deps, None

        seam = self.unit_for(ev["doc"], unit_key).kind == "seam"
        # design 单元：依据集另有本篇代码集（聚合哈希），代码变了 verdict 就过期。
        # 取轮次 plan 记下的那一份（评审当时看到的代码）；旧轮的 plan 没有这个字段，
        # 它登记的 verdict 因此不带这些键 —— verify 按 fail-closed 判过期。
        code_set = plan.get("code_set") or {}
        for f in rep.findings:
            f.location = locate(f.location) or f.location
            deps, derr = deps_for(f.location, f.basis)
            if deps is None:
                if derr == "cite":
                    invalid.append(f"发现的引用无法解析（{f.location}）：{', '.join(f.basis)[:80]}")
                else:
                    invalid.append(f"发现的位置 {f.location} 不是本单元的位置或条目")
                continue
            if seam and not self._seam_coords(
                    ev["doc"], unit_key, " ".join([f.claim, f.fix] + f.basis)):
                invalid.append(
                    f"接缝发现缺两个真实节坐标（§N.M / ChN.M）：{f.claim[:60]}")
                continue
            fid = finding_id_(ev["doc"], f.location, f.claim, unit_key)
            own_ids = ({p["id"] for p in plan["positions"]}
                       | set(self.view(ev["doc"], unit_key).entries))
            findings.append({"id": fid, "level": f.level, "location": f.location,
                             "claim": f.claim, "fix": f.fix, "basis": f.basis,
                             "check": f.check, "by": role,
                             "cross_unit": f.location not in own_ids})
            finding_events.append(dict(finding_id=fid, doc=ev["doc"], unit=unit_key,
                                       level=f.level, location=f.location, claim=f.claim,
                                       fix=f.fix, basis=f.basis, check=f.check, by=role,
                                       path=self.view(ev["doc"], unit_key).location_path(f.location)
                                            or self.unit_for(ev["doc"], unit_key).path,
                                       round_id=ev["round_id"]))
            verdict_events.append(dict(doc=ev["doc"], unit=unit_key, role=role,
                                       location=f.location, verdict="OPEN",
                                       finding_id=fid, deps=deps, round_id=ev["round_id"],
                                       quote="", cites=f.basis))
        has_inputs = bool(self.unit_for(ev["doc"], ev["unit"]).inputs)

        def downgrade_p3(v):
            """P3 是记录级：引文/依据集不成立时降为 OPEN，不拖累整份报告。

            P0/P1/P2 仍按严格规则整份 VOID；只有 P3 的 RESOLVED 误用被降级。
            """
            if self._finding_level(ev["doc"], v.finding_id) == "P3":
                return report.VerdictLine(location=v.location, verdict="OPEN",
                                          cites=list(v.cites),
                                          finding_id=v.finding_id)
            return None

        # 本报告里写了 RESOLVED / RETRACTED 行的 finding（只看写了没有，成立与否由各自的检查决定）
        closing_here = {v.finding_id for v in rep.verdicts
                        if v.verdict in ("RESOLVED", "RETRACTED") and v.finding_id}

        for v in rep.verdicts:
            v.location = locate(v.location) or v.location
            if v.verdict == "OPEN" and not v.finding_id:
                open_locs.add(v.location)
            cites_n = [c for c in v.cites]
            if v.verdict == "OK" and not cites_n and has_inputs:
                line_invalid.append(f"{v.location} 的 OK 没有写它对照了哪些上游条目")
                continue
            deps, derr = deps_for(v.location, cites_n)
            if deps is None and derr == "cite":
                # 容忍逗号拆碎的标题片段：只保留像 id/§标题的 token 重试
                filtered = [c for c in cites_n if re.search(r"#|^§|^F-[0-9a-f]{12}$|^ML-\d+$", c)]
                if not filtered:
                    # 保留 § 标题类（可能含空格）
                    filtered = [c for c in cites_n if c.startswith("§")]
                if filtered != cites_n and filtered:
                    deps, derr = deps_for(v.location, filtered)
                    if deps is not None:
                        cites_n = filtered
            if deps is None:
                if derr == "cite":
                    line_invalid.append(
                        f"verdict 的引用无法解析（{v.location}）：{', '.join(cites_n)[:80]}")
                else:
                    line_invalid.append(f"verdict 的位置 {v.location} 不是本单元的位置或条目")
                continue
            if seam and v.verdict in ("OK", "OPEN") and not self._seam_coords(
                    ev["doc"], unit_key, " ".join(cites_n)):
                line_invalid.append(
                    f"接缝 verdict 的「依据」必须给两个真实节坐标：{v.location}")
                continue
            if v.verdict in ("RESOLVED", "RETRACTED"):
                by = self._finding_by(ev["doc"], v.finding_id)
                unit_roles = {r.name for r in unit_obj.roles}
                if by is None:
                    line_invalid.append(f"{v.verdict} 引用的 {v.finding_id} 不存在")
                    continue
                if not (role == by or (by == "author" and role in unit_roles)):
                    line_invalid.append(
                        f"{v.verdict} 只能由提出者（{by}）或作者 finding 的本单元角色做出")
                    continue
                last_open = self._last_open_any(ev["doc"], v.finding_id)
                if last_open is None:
                    line_invalid.append(f"{v.verdict} 引用的 {v.finding_id} 没有 OPEN 记录")
                    continue
                if v.location != last_open["location"]:
                    line_invalid.append(
                        f"{v.verdict} 的位置 {v.location} 与 finding 的位置 "
                        f"{last_open['location']} 不一致")
                    continue
                if v.verdict == "RETRACTED":
                    why = self._retract_blocked(ev["doc"], v.finding_id, role)
                    if why:
                        line_invalid.append(why)
                        continue
                code_fixed = self._design_code_changed(unit_obj, last_open)
                if v.verdict == "RESOLVED" and last_open["deps"] == deps and not code_fixed:
                    nv = downgrade_p3(v)
                    if nv is None:
                        line_invalid.append(
                            f"{v.finding_id} 的依据集没有变化，RESOLVED 不算数（改了再来，或走裁决）")
                        continue
                    v = nv
                if v.verdict == "RESOLVED":
                    quote = re.sub(r"\s+", "", v.quote)
                    if len(quote) < 8:
                        nv = downgrade_p3(v)
                        if nv is None:
                            line_invalid.append(
                                f"{v.finding_id} 的 RESOLVED 引文过短（<8 个非空白字符）")
                            continue
                        v = nv
                    if v.verdict == "RESOLVED":
                        if getattr(unit_obj, "strict_quote", False):
                            ok_quote = self._quote_in_fix(ev, plan, v.finding_id, v.location,
                                                          last_open, v.quote)
                            reason = ("引文不在修复提交的新增行里"
                                      "（引用修复后的原文，且必须是提交里新增的那几行）")
                        else:
                            ok_quote = self._quote_in_position(
                                ev, plan, v.finding_id, v.location, last_open, v.quote,
                                allow_unchanged=code_fixed)
                            reason = ("引文不在该位置的当前文本里，或该位置自上次 OPEN 后没变，"
                                      "或引文在该位置不唯一")
                        if not ok_quote:
                            nv = downgrade_p3(v)
                            if nv is None:
                                line_invalid.append(f"{v.finding_id} 的 RESOLVED {reason}")
                                continue
                            v = nv
            if v.verdict == "OK" and v.location not in ("__unit__",):
                mine = open_blocking_here.get((mine_key, v.location), [])
                if mine:
                    # 同一份报告里已经给其中几条写了 RESOLVED / RETRACTED 行的，不再劝它「去写 RESOLVED」
                    # （D01 r26/r27 回放：它照事实行补了 RESOLVED，这句拒收语却原样再来一遍）。
                    inline = [f for f in mine if f in closing_here]
                    rest = [f for f in mine if f not in closing_here]
                    why = (f"{v.location} 的 OK 不作数：提出者在该位置有未决的阻断级 finding "
                           f"{', '.join(mine)}。")
                    if rest:
                        why += self._ok_rejected_hint(ev["doc"], unit_obj, role, rest, v.location)
                    if inline:
                        why += ("；" if rest else "") + (
                            f"{', '.join(inline)} 你在本报告里已经写了 RESOLVED / RETRACTED 行："
                            "位置 OK 不能与它们写在同一份报告里，删掉这一行 OK"
                            "（RESOLVED 行通过后位置即已覆盖；RETRACTED 的位置下一轮再给 OK）")
                    line_invalid.append(why)
                    continue
            verdicts.append({"location": v.location, "verdict": v.verdict,
                             "finding_id": v.finding_id, "cites": v.cites,
                             "quote": v.quote[:80]})
            verdict_events.append(dict(doc=ev["doc"], unit=unit_key, role=role,
                                       location=v.location, verdict=v.verdict,
                                       finding_id=v.finding_id, deps=deps,
                                       round_id=ev["round_id"], quote=v.quote[:400],
                                       cites=v.cites))
        mentioned = {v.finding_id for v in rep.verdicts if v.finding_id}
        skipped = [f["id"] for f in owed_here
                   if f["id"] not in mentioned and f["location"] not in open_locs]
        return {"findings": findings, "verdicts": verdicts, "invalid": invalid,
                "line_invalid": line_invalid, "skipped": skipped,
                "finding_events": finding_events, "verdict_events": verdict_events}

    def _design_code_changed(self, unit_obj, last_open: dict) -> bool:
        """design（code）单元：finding 的修复常落在 os/ 实现而不是设计文档。设计节没变、
        但 os/ 自该 finding 上次 OPEN 的那一轮之后有提交，也算「改了再来」。

        以前的做法更宽：任何一次触及 os/ 的提交都直接把 code 单元里**所有**未决 finding
        （含 P1）标成已处置，从阻断清单里抹掉——哪怕提交只是改了一行无关注释（夹具上已复现）。
        现在「已处置」只认提出者的 RESOLVED / RETRACTED；这条只是让 RESOLVED 能被合法地给出。
        """
        if unit_obj.kind != "design":
            return False
        rnd = next((e for e in self.events() if e["kind"] == "round"
                    and e.get("round_id") == last_open.get("round_id")), None)
        base = (rnd or {}).get("head") or ""
        return bool(base and gitio.commits_touching(["os"], base, self.root))

    def _quote_in_position(self, ev, plan, fid: str, location: str, last_open: dict,
                           quote: str, allow_unchanged: bool = False) -> bool:
        """§19 判据：引文必须在该位置的**当前文本**里，且该位置的 blob 自上次 OPEN 后变过。

        不再要求「必须是 diff 的 + 行」——那会逼出「在旁边加一行凑引文」的假工作。
        位置文本里引文必须唯一，避免 `cstart()` 这类到处出现的短串。
        `allow_unchanged`：design 单元的修复落在 os/ 时，设计节没变也接受（引文仍须在、且唯一）。
        """
        loc = location.strip()
        key = f"{ev['unit']}:{loc}"
        v = self.view(ev["doc"], ev["unit"])
        blob = v.blobs.get(key)
        pos = next((p for p in v.positions if p.id == loc), None)
        entry = v.entries.get(loc) if pos is None else None
        if blob is None:
            finding = next((e for e in reversed(self.events())
                            if e["kind"] == "finding" and e.get("finding_id") == fid), None)
            if finding and finding.get("unit") != ev["unit"]:
                v2 = self.view(ev["doc"], finding["unit"])
                blob = v2.blobs.get(f"{finding['unit']}:{loc}")
                pos = next((p for p in v2.positions if p.id == loc), None)
        if blob is None and entry is not None:
            blob = v.blobs[loc]          # 条目位置（scope#ML-n 这类）：blob 与文本直接取条目
        if blob is None:
            return False
        was = last_open.get("deps", {})
        if not allow_unchanged and any(k in was and was[k] == blob for k in (key, loc)):
            return False
        if pos is not None:
            text = pos.text(v.lines)
        elif entry is not None:
            text = entry.text(v.lines)
        else:
            text = ""
        q = re.sub(r"\s+", "", quote)
        if len(q) < 8:
            return False
        text_c = re.sub(r"\s+", "", text)
        if q not in text_c:
            return False
        return text_c.count(q) == 1

    def _quote_in_fix(self, ev, plan, fid: str, location: str, last_open: dict,
                      quote: str) -> bool:
        """RESOLVED 引文必须（1）出现在**最后一次** OPEN 之后的新增行里，
        （2）当前仓库里仍有这段文字（避免引用后来被删掉的旧修复）。"""
        round_ev = next((e for e in self.events() if e["kind"] == "round"
                         and e.get("round_id") == last_open.get("round_id")), None)
        if round_ev is None:
            return False
        added = gitio.added_lines_since_time(round_ev["at"], None, self.root)
        q = re.sub(r"\s+", "", quote)
        if q not in re.sub(r"\s+", "", added):
            return False
        line = max((x for x in quote.splitlines() if x.strip()), key=len, default="")
        if len(re.sub(r"\s+", "", line)) < 8:
            return False
        finding = next((e for e in reversed(self.events())
                        if e["kind"] == "finding" and e.get("finding_id") == fid), None)
        allowed: set[str] = set()
        if finding:
            if finding.get("path"):
                allowed.add(finding["path"])
            try:
                allowed.add(self.unit_for(ev["doc"], finding["unit"]).path)
            except Exception:
                pass
            text = str(finding.get("claim", "")) + " " + str(finding.get("fix", ""))
            for m in re.findall(r"\b(\d{2}-[a-z0-9-]+)\b", text):
                allowed.add(f"rewrite-notes/meta/scope/01-stage-kernel/{m}.md")
                allowed.add(f"rewrite-notes/01-stage-kernel/{m}.md")
        q = re.sub(r"\s+", "", quote)
        for path in allowed:
            fp = self.root / path
            if fp.is_file() and q in re.sub(r"\s+", "", fp.read_text(
                    encoding="utf-8", errors="replace")):
                return True
        return False

    def _last_open(self, doc: str, fid: str, role: str) -> dict | None:
        last = None
        for e in self.events():
            if (e["kind"] == "verdict" and e.get("doc") == doc
                    and e.get("finding_id") == fid and e.get("role") == role
                    and e.get("verdict") == "OPEN"):
                last = e
        return last

    def _last_open_any(self, doc: str, fid: str) -> dict | None:
        last = None
        for e in self.events():
            if (e["kind"] == "verdict" and e.get("doc") == doc
                    and e.get("finding_id") == fid and e.get("verdict") == "OPEN"):
                last = e
        return last

    def _finding_level(self, doc: str, fid: str) -> str | None:
        level = None
        for e in self.events():
            if (e["kind"] == "finding" and e.get("doc") == doc
                    and e.get("finding_id") == fid):
                level = e.get("level")
        return level

    def _finding_by(self, doc: str, fid: str) -> str | None:
        by = None
        for e in self.events():
            if (e["kind"] == "finding" and e.get("doc") == doc
                    and e.get("finding_id") == fid):
                by = e.get("by")
        return by

    def _adjudicated(self, doc: str, fid: str) -> bool:
        """主对话是否已对这条 finding 登记过反驳（decide ADJUDICATE）。"""
        return any(e["kind"] == "decide" and e.get("doc") == doc and any(
            d.get("finding_id") == fid and d.get("disposition") == "ADJUDICATE"
            for d in e.get("decisions") or []) for e in self.events())

    def _retracted_blocking(self, doc: str) -> list[dict]:
        """最后一次提出者结论是 RETRACTED、且当前级别属阻断级的 finding，附主对话登记过的反驳点。

        撤回不产生修复合并。阻断级 finding 经主对话反驳、提出者认可之后结清，是两方合意；
        引擎分不清反驳是否成立，终审时原样列给作者。当前状态可能因位置又变而回到 open，
        这里不看当前状态，只看最后一次结论。
        """
        evs = self.events()
        skel = {e["seq"] for e in evs if e["kind"] == "dispatch" and is_skeleton_dispatch(e)}
        info: dict[str, dict] = {}
        last: dict[str, str] = {}
        for e in evs:
            if e.get("doc") != doc:
                continue
            k, fid = e["kind"], e.get("finding_id")
            if k == "finding" and e.get("dispatch") not in skel:
                info[fid] = {"id": fid, "level": e.get("level"), "location": e.get("location"),
                             "claim": e.get("claim") or "", "by": e.get("by"), "points": []}
            elif k == "reclassify" and fid in info:
                info[fid]["level"] = e.get("level")
            elif (k == "verdict" and fid in info and not e.get("void")
                  and e.get("verdict") in ("OPEN", "RESOLVED", "RETRACTED")
                  and e.get("role") in (info[fid]["by"], "author")):
                last[fid] = e["verdict"]
            elif k == "decide":
                for d in e.get("decisions") or []:
                    if d.get("disposition") == "ADJUDICATE" and d.get("finding_id") in info:
                        info[d["finding_id"]]["points"] += d.get("points") or []
        return [info[fid] for fid, verdict in last.items()
                if verdict == "RETRACTED" and info[fid]["level"] in BLOCKING]

    def _retract_blocked(self, doc: str, fid: str, role: str) -> str:
        """提出者能不能撤回这条 finding：不能就返回理由，能就返回空串。

        RETRACTED 曾比 RESOLVED 还容易：RESOLVED 要求位置变过并引用修复后的原文，
        RETRACTED 不要求任何东西变过，依据写上自己的位置 id 就行——阻断级 finding
        可以凭提出者一行字消失，位置再写个 OK 就通过（作者 2026-12-04 指出的逃逸口）。
        现在 P0/P1/P2 只有主对话登记过反驳（ADJUDICATE，账本里带可核验的反驳点）之后
        才接受撤回；P3 是记录级，自我更正不限。作者的 finding 只有作者自己能了结
        （author resolve），或由本单元角色用 RESOLVED 确认已修，角色不能替作者撤回。
        """
        if role == "author":
            return ""
        if self._finding_by(doc, fid) == "author":
            return (f"{fid} 是作者的 finding：本单元角色只能用 RESOLVED 确认已修好（或写 OPEN），"
                    f"不能替作者撤回")
        level = self._finding_level(doc, fid)
        for e in self.events():
            if (e["kind"] == "reclassify" and e.get("doc") == doc
                    and e.get("finding_id") == fid):
                level = e.get("level")
        if level == "P3" or self._adjudicated(doc, fid):
            return ""
        return (f"{fid} 是 P0/P1/P2，提出者不能单方面撤回：已修好写 RESOLVED（引用修复后的原文），"
                f"仍成立写 OPEN；认为原主张不成立，先写 OPEN 并在行里说明，"
                f"等主对话登记反驳（decide ADJUDICATE）后再 RETRACTED")

    def _unchanged_since_open(self, doc: str, unit_key: str, fid: str, location: str,
                              v=None) -> bool | None:
        """提出者上次判 OPEN 之后，这条 finding 的位置内容变没变。

        与 RESOLVED 的准入判据同源（`_quote_in_position`）：上次 OPEN 的依据集里记着当时位置的
        内容哈希，拿它和现在的比。True = 没变（RESOLVED 不作数）；False = 变过；
        None = 无从比较（上次 OPEN 没记这个位置，或位置已不在）——准入同样不会被「位置没变」拦。
        """
        last = self._last_open_any(doc, fid)
        if last is None:
            return None
        loc = location.strip()
        if v is None:
            v = self.view(doc, unit_key)
        key = f"{unit_key}:{loc}"
        blob = v.blobs.get(key)
        if blob is None and loc in v.entries:
            blob = v.blobs[loc]
        if blob is None:
            return None
        was = last.get("deps") or {}
        hit = [k for k in (key, loc) if k in was]
        if not hit:
            return None
        return any(was[k] == blob for k in hit)

    def _since_open_note(self, doc: str, unit, fid: str, location: str, v) -> str:
        """提示词里挂在未决 finding 后面的一句机械事实：位置自提出者上次判 OPEN 之后变没变。

        评审者读不到 diff，自己判断不了 RESOLVED 的前置条件，规则文字又写着「位置没变时
        RESOLVED 不作数」。D01 草稿账本 outline-ch12 r26/r27：§2.1 两次都已按修法改掉，模板里
        也有现成的 RESOLVED 行，editor-outline 却先给位置写 OK（被拒），再写 OPEN，把一条已修好
        的 finding 判成了「争议」。
        """
        last = self._last_open_any(doc, fid)
        if last is None:
            return ""
        same = self._unchanged_since_open(doc, unit.key, fid, location, v)
        if same is None:
            return ""
        rnd = str(last.get("round_id") or "")[:3]
        if same is False:
            how = "" if getattr(unit, "strict_quote", False) else "（引文取当前位置里的原文）"
            return (f"\n  位置自你上次判 OPEN（{rnd}）之后已经变过：问题已不在这里，就对这条 finding "
                    f"写 RESOLVED{how}，不要只给位置 OK")
        if unit.kind == "design" and self._design_code_changed(unit, last):
            return (f"\n  设计节自你上次判 OPEN（{rnd}）之后没有变，但本篇代码此后有提交："
                    "修复落在代码里时也可以写 RESOLVED（引文取设计节里仍然成立的原文）")
        return (f"\n  位置自你上次判 OPEN（{rnd}）之后没有变：RESOLVED 不作数——仍成立写 OPEN；"
                "认为原主张不成立，就写 OPEN 并在行里说明（主对话登记反驳之后才能撤回）")

    def _ok_rejected_hint(self, doc: str, unit, role: str, fids: list[str], location: str) -> str:
        """提出者对挂着未决阻断 finding 的位置写了 OK：逐条告诉它现在该写什么。

        这是评审者在 preflight 里当场看到的句子，是它决定「写 RESOLVED 还是写 OPEN」的时刻。
        """
        parts = []
        for fid in fids:
            last = self._last_open_any(doc, fid)
            rnd = str((last or {}).get("round_id") or "")[:3]
            if self._finding_by(doc, fid) == "author" and role != "author":
                parts.append(f"{fid} 是作者的 finding：修好了写 RESOLVED，仍成立写 OPEN（不能替作者撤回）")
                continue
            if self._adjudicated(doc, fid):
                parts.append(f"{fid}：主对话已登记反驳，核实成立就写 RETRACTED")
                continue
            same = self._unchanged_since_open(doc, unit.key, fid, location)
            if same is False:
                # strict_quote 单元（引文须是修复提交的新增行）不提「取当前位置里的原文」
                how = "" if getattr(unit, "strict_quote", False) else "（引文取当前位置里的原文）"
                parts.append(f"{fid}：位置自你上次判 OPEN（{rnd}）后已变，修好了就写 RESOLVED" + how)
            elif same is True and not (unit.kind == "design" and self._design_code_changed(unit, last)):
                parts.append(f"{fid}：位置自你上次判 OPEN（{rnd}）后没变，RESOLVED 不作数，仍成立写 OPEN")
            else:
                parts.append(f"{fid}：修好了写 RESOLVED，仍成立写 OPEN")
        return "对每一条给出去向——" + "；".join(parts)

    # -- 无人值守编排 -------------------------------------------------------
    def next_action(self, doc: str) -> dict:
        """按单元依赖顺序给出下一个动作：plan / dispatch / decide / gates / done。

        只读推导；不写账本。主对话按返回的 action 执行，再回来调用。
        """
        for key in self.docs.get(doc, ()):
            state = self.verify(doc, key)
            if state["converged"]:
                continue
            unit = self.unit_for(doc, key)
            rounds = [e for e in self.events() if e["kind"] == "round"
                      and e.get("doc") == doc and e.get("unit") == key]
            if not rounds:
                return {"doc": doc, "unit": key, "action": "plan", "cause": "首次",
                        "why": "本单元还没有开过轮"}
            last = rounds[-1]
            plan_path = self.root / last.get("plan_path", "")
            plan = json.loads(plan_path.read_text(encoding="utf-8")) if plan_path.is_file() else {}
            dispatched = {e.get("role") for e in self.events()
                          if e["kind"] == "dispatch" and e.get("round_id") == last["round_id"]
                          and not e.get("void")}
            # 按**本轮计划的角色**算缺派发。以前按单元的全部角色算：本轮没安排的角色
            # 也被列成「缺」，`next` 给出一个没有提示文件可派的 dispatch，主对话只能绕开它。
            planned = list(last.get("roles") or plan.get("prompts", {}).keys())
            missing = [r for r in planned if r not in dispatched]
            stale = self._round_stale(plan) if missing else ""
            if missing and stale:
                # 要补派的那一轮开轮之后规则/必读内容变了：按它的提示派发的报告登记时一律作废，
                # 不如现在就开新轮（否则主对话会把这一轮重新派一遍再全部作废）。
                # 没有缺派发时不走这里：已评审的 verdict 不因工具批次过期，缺的只是重跑门。
                return {"doc": doc, "unit": key, "action": "plan", "cause": "重判",
                        "stale_round": last["round_id"],
                        "why": f"上一轮（{last['round_id']}）还有 {len(missing)} 个角色缺报告，且{stale}；"
                               "它的派发登记时会作废，开新轮"}
            if missing:
                attempts = [e for e in self.events()
                            if e["kind"] == "dispatch"
                            and e.get("round_id") == last["round_id"]
                            and e.get("role") in missing]
                why = "本轮还有角色没有登记报告"
                if attempts:
                    why += f"（已有 {len(attempts)} 次无效派发"
                    reasons = attempts[-1].get("reasons") or []
                    if reasons:
                        why += "；上次原因：" + "；".join(str(x) for x in reasons[:2])
                    why += "）"
                # 刹车：同一角色在本轮连续作废达到上限就不再建议重派。历史上（轮,角色）作废
                # 次数 ≥4 的两例：一例始终没产出报告，另一例到第 6 次才成功——无人值守时
                # 主对话会一直重派下去。解除办法是查明原因后开新轮（plan 重判），不是在旧轮里重试。
                stuck = {}
                for r in missing:
                    rs = [e for e in attempts if e.get("role") == r]
                    if len(rs) >= STUCK_AFTER:
                        stuck[r] = [str(x) for x in (rs[-1].get("reasons") or [])[:3]]
                if stuck:
                    missing = [r for r in missing if r not in stuck]
                    why += ("；" + "、".join(stuck) + f" 已连续作废 ≥{STUCK_AFTER} 次，本轮不再重派"
                            + ("（查明原因后开新轮）" if not missing else ""))
                if not missing:
                    return {"doc": doc, "unit": key, "action": "stalled",
                            "round": last["round_id"], "stuck": stuck,
                            "why": f"本轮剩下的角色已连续作废 ≥{STUCK_AFTER} 次：不要继续重派。"
                                   "先看 stuck 里的原因（供应商/模型/必读文件读不到…），处理后 "
                                   "`plan --cause 重判` 开新轮；处理不了就报告作者"}
                # 已经有首条消息逐字一致的子会话（多半还在跑）的角色：提醒主对话别重复派发
                pending: dict[str, list[str]] = {}
                try:
                    for s_ in self._round_sessions(last):
                        for r in missing:
                            if r in pending:
                                continue
                            if self._first_user_text(s_).strip() == self._wanted_first(last, plan, r):
                                pending.setdefault(r, []).append(s_.id)
                except Exception:       # 会话库读不到不影响给出下一步
                    pending = {}
                if pending:
                    why += ("；" + "、".join(pending)
                            + " 已有首条消息一致的子会话（可能仍在运行）：等它结束或用 recover 回收，不要重复派发")
                return {"doc": doc, "unit": key, "action": "dispatch",
                        "round": last["round_id"],
                        "pending_sessions": pending, "stuck": stuck,
                        "roles": {r: plan.get("prompts", {}).get(r, {})
                                  for r in missing},
                        # 首条消息逐字用这段引子（几十个字符）。完整任务说明由子代理自己 Read，
                        # 读回执会核对；主对话不需要、也不要把提示文件读进自己的上下文。
                        "bootstrap": {r: (plan.get("prompts", {}).get(r, {}).get("bootstrap") or "").strip()
                                      for r in missing
                                      if plan.get("prompts", {}).get(r, {}).get("bootstrap")},
                        "prompt": {r: plan.get("prompts", {}).get(r, {}).get("path", "")
                                   for r in missing},
                        "out": {r: plan.get("prompts", {}).get(r, {}).get("out", "")
                                for r in missing},
                        "why": why}
            need_clean = state.get("clean_rounds_required", 2)
            have_clean = state.get("clean_rounds", 0)
            full_demand = (not state["open_blocking"] and not missing
                           and not any(state["uncovered"].values()) and state["gates_ok"]
                           and not state["open_p3"])
            if full_demand and have_clean < need_clean:
                # 洁净轮还没凑够：再判一轮，对全部位置重判。
                return {"doc": doc, "unit": key, "action": "plan", "cause": "重判",
                        "why": f"位置已全部覆盖、没有未决 finding；收敛要求连续 {need_clean} 轮没有 "
                               f"P0/P1/P2，当前 {have_clean} 轮：对全部位置再判一轮"
                               "（这一轮只有 P3 或没有发现，修掉 P3 就收敛）"}
            if state.get("contested"):
                # 带上轮次号和待处置清单：提示叫主对话「先 decide ADJUDICATE」，得让它能直接照做
                # （与下面 decide 动作同一组字段）。
                return {"doc": doc, "unit": key, "action": "author",
                        "contested": state["contested"],
                        "round": last["round_id"],
                        "open": [f["id"] for f in state["open_blocking"]],
                        "why": "同一 finding 已在 3 份报告里被判 OPEN，交作者了结。"
                               "主对话若有可核验的反驳，可先 decide ADJUDICATE：之后 next 会给一次"
                               "重判，评审者仍 OPEN 再回到这里"}

            def _churn_stall() -> dict | None:
                # 生成式挑刺刹车（2026-12-05，D01 outline-ch12 r28→r43 实测）：最近连续
                # FINDING_CHURN_ROUNDS 轮每轮都冒出全新的 finding、没有新的 P0/P1，而最近一轮
                # 把洁净计数打脏——修一轮、换一处再报一条，计数器每轮清零，永远到不了「连续
                # 两轮只有 P3」。只挂在「下一步是 decide / fix」上：作者把这一批 resolve/defer
                # 掉之后没有待办，就不该再刹。只有 P3 的轮是洁净轮，到不了这里（修掉即收敛）。
                if have_clean:
                    return None
                churn = self._finding_churn(doc, key)
                if not churn:
                    return None
                det = "；".join(f"{x['round'][:13]} 新报 {'、'.join(x['new'])}"
                                for x in churn["findings"])
                return {"doc": doc, "unit": key, "action": "stalled",
                        "finding_churn": churn,
                        "why": f"最近 {len(churn['rounds'])} 轮重判每轮都在报全新的 finding"
                               f"（{det}），且最近一轮有阻断级发现：评审在生成新问题、不在"
                               "核验修复，洁净轮计数每轮清零，永远到不了「连续两轮只有 P3」。"
                               "人工裁决：(a) 作者对本批 finding 逐条 resolve/defer 记账；"
                               "(b) 换评审模型；或 (c) 作者下一条消息后用 "
                               "`python3 -m tools.wf author --act read --mid <作者消息 id> --doc <doc> "
                               "--result not-read` 登记一次作者事件，再 `plan --cause 作者指令` 开一轮"}

            def _skipped_next() -> dict | None:
                # 漏判的处置行（`_skipped_blocking`）：没到阈值就点名补判，连续 SKIPPED_STUCK 轮就刹；
                # 没有漏判返回 None。第一次漏判不刹——那一轮还有别的有效结论，不是「零新增」；
                # 补判的一轮仍没有它的处置行，对它就是零新增（作者规则：任一轮零新增有效结论即停并报告）。
                # 还有位置没覆盖时都不归它管（到没到阈值都一样）：内容变了必须重审，那一轮本来
                # 就有活要干，next 走得到「未覆盖 → 重判」；漏判的计数不会因此清零。
                sk = self._skipped_blocking(doc, key, state)
                if not sk:
                    return None
                if any(state["uncovered"].values()):
                    return None
                last_rid = last["round_id"]
                stuck = {fid: n for fid, n in sk.items() if n >= self.SKIPPED_STUCK}
                if stuck:
                    lift = self._skipped_lifted(doc, last)
                    if not lift:
                        return {"doc": doc, "unit": key, "action": "stalled",
                                "skipped_stuck": stuck, "round": last_rid,
                                "open": [f["id"] for f in state["open_blocking"]],
                                "why": self._skipped_stuck_why(doc, stuck)}
                    return {"doc": doc, "unit": key, "action": "plan", "cause": lift,
                            "round": last_rid, "skipped_stuck": stuck, "skipped": list(stuck),
                            "why": "漏判刹车已解除（上一轮之后有作者事件，或开轮后规则变了）："
                                   f"再判一轮，评审者要对 {', '.join(stuck)} 写处置行"}
                return {"doc": doc, "unit": key, "action": "plan", "cause": "重判",
                        "round": last_rid, "skipped": list(sk),
                        "why": f"上一轮（{last_rid}）评审者没有给未决阻断 finding {', '.join(sk)} "
                               "有效处置行（没写，或写了被判无效；位置本身已有有效 verdict，"
                               "位置级核对看不出来）：再判一轮补上"}

            # 位置没有有效 verdict 时先开重判轮：此时 finding 的 OPEN 往往只是「verdict 随
            # 内容变化过期」，decide 无从下手（FIX 需要提交，而刚改的就是内容）。
            #
            # 但「内容没变、finding 仍成立」是另一种情况：评审者上一轮看到的就是这份文本，
            # 再重判一次只会原样再报同一个 finding（D01 scope 的 r02→r03 实测：scope 文件
            # 自 2026-12-01 起没动过，同一 P2 每轮重报）。旧顺序把这种情况也送进 plan 重判，
            # 而重判每轮都产出新的 finding 事件 → `_idle_since_last_round` 永远看不到
            # 「零新增」→ plan 一直被放行 → decide 永远轮不到：稳定的死循环。
            #
            # 判据：位置自最后一次 OPEN 后没变过 → 先按「决定」推进，而不是再判一次：
            #   无决定 → decide；FIX 未提交 → fix；ESCALATE → author；
            #   ADJUDICATE / FIX 已提交 → 重判一轮（反驳已进提示，提出者可 RETRACT）。
            if state["open_blocking"]:
                bm = self.blobmap(doc)
                unchanged = [f for f in state["open_blocking"]
                             if self._finding_unchanged_since_open(doc, f, bm)]
                if unchanged:
                    dec = {f["id"]: self._effective_decision(doc, key, f["id"]) for f in unchanged}
                    escalated = [f["id"] for f in unchanged
                                 if (dec[f["id"]] or {}).get("disposition") == "ESCALATE"]
                    if escalated:
                        return {"doc": doc, "unit": key, "action": "author",
                                "escalated": escalated,
                                "why": "这些阻断项已标 ESCALATE 且位置没变：等作者处理"}
                    # 决定已经给过（ADJUDICATE），提出者看到反驳后仍对同一份内容写 OPEN：
                    # 这是争议，不是「还没决定」。再 decide 一次只会重复同一段文字。
                    # 作者 finding 上的 ADJUDICATE 不在此列：评审者无权据此撤回，反驳也从没进过
                    # 它的提示（旧账本里才有这种记录）——那是「还没决定」，下面照常给 decide。
                    rejected = [f["id"] for f in unchanged
                                if f.get("by") != "author"
                                and (self._decision_before_last_open(doc, key, f["id"]) or {}
                                    ).get("disposition") == "ADJUDICATE"]
                    if rejected:
                        return {"doc": doc, "unit": key, "action": "author",
                                "contested": [{"id": x} for x in rejected],
                                "why": "反驳已登记并随提示交给提出者，内容没变却仍判 OPEN：交作者裁决"}
                    undecided = [f["id"] for f in unchanged if dec[f["id"]] is None]
                    if undecided:
                        braked = _churn_stall()
                        if braked:
                            braked["open"] = [f["id"] for f in state["open_blocking"]]
                            return braked
                        return {"doc": doc, "unit": key, "action": "decide",
                                "round": last["round_id"],
                                "open": [f["id"] for f in state["open_blocking"]],
                                "unchanged": [f["id"] for f in unchanged],
                                "why": "有未决阻断 finding，且它指向的位置自最后一次 OPEN 后"
                                       "没有变过：重判只会原样再报同一个问题，必须逐条给修复去向"
                                       "（FIX 要改文件并提交；认为不是缺陷用 ADJUDICATE + 可核验反驳点）"}
                    undone = set(self._undone_fix_commits(doc, key))
                    fix_waiting = [f["id"] for f in unchanged
                                   if (dec[f["id"]] or {}).get("disposition") == "FIX"
                                   and f["id"] in undone]
                    if fix_waiting:
                        # 这里不给「修了几次」刹车：能走到这说明该文件自上次 OPEN 后零提交，
                        # 数提交永远数不到上限。阻断项反复 OPEN 由 contested 交作者收口；
                        # 主对话什么都不改、只反复调 next 的情形见 README「已知限制」。
                        braked = _churn_stall()
                        if braked:
                            braked["open"] = fix_waiting
                            return braked
                        return {"doc": doc, "unit": key, "action": "fix",
                                "round": last["round_id"], "open": fix_waiting,
                                "why": "这些阻断项已标 FIX，但还没有触及该位置的提交："
                                       "改文件并提交，再回 next。若认为已修好或确实修不了："
                                       "重新 decide 给 ESCALATE（修过一次仍被判 OPEN 时允许）"
                                       "或 ADJUDICATE——不要原样重复 fix"}
                    # 决定已给、可推进的只有「让提出者看到决定后再判一次」：
                    # ADJUDICATE 的反驳点已随提示发出；FIX 的提交也已在盘上。
                    all_decided = all(self._effective_decision(doc, key, f["id"])
                                      for f in state["open_blocking"])
                    if all_decided:
                        return _skipped_next() or {
                            "doc": doc, "unit": key, "action": "plan",
                            "cause": "重判",
                            "why": "阻断 finding 已有决策且可重判：对位置再判一轮"}
            # 未清 P3 先修。排在「未覆盖 → 重判」之前：P3 的位置可能因为上游变化而 verdict 过期，
            # 那时若先去重判，同一个 P3 只会被原样再报一遍（每轮都有新 finding 事件，空转闸
            # 也拦不住），fix 永远轮不到（2026-12-04 模拟器 S13 实测：5 轮重判、0 次 fix）。
            if state["open_p3"]:
                stuck = self._fix_stuck(doc, key, state["open_p3"])
                if stuck:
                    return {"doc": doc, "unit": key, "action": "stalled",
                            "fix_stuck": stuck, "round": last["round_id"],
                            "why": "这些 P3 没有被修（"
                                   + "；".join(f"{k}：{v}" for k, v in stuck.items())
                                   + "）：未清 P3 必须当轮修掉，而 next 对它只会给 fix。"
                                   "人工看——改对位置，或 author resolve/ defer"}
                if state.get("tail"):
                    # 作者 2026-12-05 修订案：已连续两轮只有 P3，评审到此为止，不再开评审轮；
                    # 改动不经评审，所以提交前必须自查（design 单元是代码：改完过一遍、跑测试）。
                    if unit.kind == "design":
                        what, check = "代码", ("提交前自查这次代码改动：只改了这条 P3 与必要联动，"
                                               "没有低级失误；跑一遍相关测试确认符合预期")
                    else:
                        what, check = "句子", "提交前自查这次提交有没有低级失误"
                    # 还有位置没覆盖（多半是上游条目变了）：修完 P3 也还要再判一轮，不能说「到此为止」
                    after = ("提交后回 next 跑门，门过即收敛，不要再开评审轮"
                             if not any(state["uncovered"].values()) else
                             "提交后回 next：还有位置要补判（它们引用的产物之外的内容变了），"
                             "届时再判一轮全量；那一轮只有 P3 的话修掉、跑门即收敛")
                    return {"doc": doc, "unit": key, "action": "fix",
                            "round": last["round_id"], "tail": state["tail"],
                            "open": [f["id"] for f in state["open_p3"]],
                            "why": f"收尾：已连续 {have_clean} 轮只有 P3，评审到此为止。修掉 P3、"
                                   f"自查提交——只修这些 P3（连同修复必须联动的{what}）；{check}；"
                                   f"{after}（确实不该改的，用 author --act defer / resolve 给去向）"}
                return {"doc": doc, "unit": key, "action": "fix",
                        "round": last["round_id"],
                        "open": [f["id"] for f in state["open_p3"]],
                        "why": "未清 P3 必须当轮修掉；修完提交，再回 next"
                               "（确实不该改的，用 author --act defer / resolve 给去向）"}
            if any(state["uncovered"].values()):
                stuck = self._uncovered_stuck(doc, key, state)
                if stuck:
                    return {"doc": doc, "unit": key, "action": "stalled",
                            "uncovered_stuck": stuck,
                            "why": "同一（角色，位置）已连续 "
                                   + "、".join(f"{k}×{v}" for k, v in stuck.items())
                                   + f" 轮被安排评审却没有给出有效 verdict：再开一轮只会重复无效行或漏判。"
                                   "查上一份报告的无效行原因（preflight / result 的 line_invalid），"
                                   "换模型或修提示后再开轮；处理不了就报告作者"}
                if have_clean >= 1 and not state["open_blocking"]:
                    # 已经有洁净轮在手、没有未决 finding：plan 把这一轮开成全量（安排全部位置）。
                    # 有阻断 finding 未决时 plan 只派要判的位置，不能说「对全部位置通读」。
                    return {"doc": doc, "unit": key, "action": "plan", "cause": "重判",
                            "tail": state.get("tail"),
                            "why": "有位置在这段洁净轮里没被判过（或产物之外的依据变了）："
                                   "再判一轮，对全部位置通读；只有 P3 的话修掉、跑门即收敛"}
                return {"doc": doc, "unit": key, "action": "plan",
                        "cause": "重判",
                        "why": "位置没有有效 verdict，先重判再决定修复去向"}
            if state["open_blocking"]:
                undecided = [f["id"] for f in state["open_blocking"]
                             if self._last_decision(doc, key, f["id"]) is None]
                if undecided:
                    return {"doc": doc, "unit": key, "action": "decide",
                            "round": last["round_id"],
                            "open": undecided,
                            "why": "有未决阻断 finding，需要修复决策"}
                return _skipped_next() or {
                    "doc": doc, "unit": key, "action": "plan",
                    "cause": "重判",
                    "why": "阻断 finding 已有决策且位置已变/可重判：对位置再判一轮"}
            if state["gates_missing"]:
                stuck = self._gate_stuck(doc, key, state["gates_missing"])
                if stuck:
                    # 同一份内容上连续失败 ≥3 次：门不会因为重跑而变绿。
                    # 这是真红（要改产物），不是「再跑一次试试」——qemu 门一次 7 分钟。
                    return {"doc": doc, "unit": key, "action": "stalled",
                            "gates": stuck,
                            "why": "这些门在当前内容上已连续失败（"
                                   + "、".join(f"{k}×{v}" for k, v in stuck.items())
                                   + "）：重跑不会变绿，要么改产物，要么报告作者"}
                return {"doc": doc, "unit": key, "action": "gates",
                        "missing": state["gates_missing"],
                        "why": "机械门没有在当前位置/内容上通过。用 `python3 -m tools.wf gates "
                               f"--doc {doc} --unit {key}` 登记——单跑门工具不写账本，不作数；"
                               "同一份内容连续红 3 次是真红，要改产物"}
            return {"doc": doc, "unit": key, "action": "stalled",
                    "why": "没有未决阻断、没有缺覆盖、门也过了，但 verify 仍未收敛（看 upstream/clean）"}
        return {"doc": doc, "action": "done", "why": "全部单元 converged"}

    UNCOVERED_STUCK = 3
    FIX_STUCK = 2
    FINDING_CHURN_ROUNDS = 4
    # 未决阻断 finding 连续几轮「被安排给提出者却没有处置行」才刹。第一次漏判不刹：那一轮还有别的
    # 有效结论；补判的一轮仍没有它，对它就是零新增——作者规则「任一轮零新增有效结论即停并报告」。
    # 要改成第一次漏判就停（或与位置的漏判刹车同为 3 轮），只动这个数。
    SKIPPED_STUCK = 2

    def _finding_churn(self, doc: str, key: str) -> dict | None:
        """最近连续 ≥FINDING_CHURN_ROUNDS 个「重判」轮，每轮都报出全新的 finding（id 首次出现）
        且没有新的 P0/P1。某轮没有新 finding（或出了 P0/P1，或不是重判轮）就断链。

        「新」按 finding id 判：id 是 (doc, unit, 位置, 主张) 的哈希——同一问题原样重报是同一个 id，
        不算挑刺；每次换个说法才生成新 id。阈值取 4（不是 3）：收敛只差全量轮时，让机器自己先
        跑一轮全量确认——那一轮若无新 finding 就正常收敛，不抢先刹停。
        骨架派发的占位 finding 不算（与 `_all_findings` 一致）；没有派发的轮跳过、不断链
        （与 `_clean_rounds` 的 skip 语义一致）；旧账本的起因名（重派/确认/清扫…）按规范化后的算。
        """
        evs = self.events()
        levels = self._finding_levels(doc)
        skel = {e["seq"] for e in evs if e["kind"] == "dispatch" and is_skeleton_dispatch(e)}
        rounds = [e for e in evs if e["kind"] == "round" and e.get("doc") == doc
                  and e.get("unit") == key]
        seen: set[str] = set()
        run: list[dict] = []
        for r in rounds:
            finds = [e for e in evs if e["kind"] == "finding"
                     and e.get("round_id") == r["round_id"] and e.get("dispatch") not in skel]
            new = [e for e in finds if e["finding_id"] not in seen]
            for e in finds:
                seen.add(e["finding_id"])
            if not any(e["kind"] == "dispatch" and e.get("round_id") == r["round_id"]
                       for e in evs):
                continue          # 没有派发的轮：跳过，不断链（与洁净轮计数一致）；
                                  # 它记录的 finding 仍进 seen——以后再报同一条不算新
            bad = [e for e in new if levels.get(e["finding_id"]) in ("P0", "P1")]
            if canonical_cause(r.get("cause") or "") != "重判" or not new or bad:
                run = []
                continue
            run.append({"round": r["round_id"],
                        "new": [f"{levels.get(e['finding_id'], '?')}@{e.get('location', '')}"
                                f" {e['finding_id'][-6:]}" for e in new]})
        if len(run) < self.FINDING_CHURN_ROUNDS:
            return None
        return {"rounds": [x["round"] for x in run], "findings": run}

    def _fix_stuck(self, doc: str, key: str, findings: list[dict]) -> dict[str, str]:
        """这些 P3 的 fix 是否已经空转：{finding id: 原因}，空表 = 没卡住。

        P3 没有 decide、也不进争议（记录级），`fix` 是 `next` 对它唯一会给的动作。判据一条：
        自它最后一次 OPEN 的那一轮起，已有 ≥FIX_STUCK 个触及本单元产物的提交，它的位置却没变——
        主对话在改别的东西，没管这条 P3。没有这条，`next` 会无限给 fix（2026-12-04 夹具 12.48b：
        `['fix' × 12]`）。

        不按「被 OPEN 了几次」判：P3 只有记录级，位置照常通过，纯 P3 的流程两轮洁净就收敛，
        数 OPEN 次数在这里用不上；在别的阻断项还在修的流程里，它反而会为一个小问题把整个
        单元停掉。阻断项不用这里：反复 OPEN 由 contested 交作者。
        """
        evs = self.events()
        unit = self.unit_for(doc, key)
        watch = [unit.path] + (["os"] if unit.kind == "design" else [])
        out: dict[str, str] = {}
        for f in findings:
            rid = self._last_open_round(doc, f["id"])
            rnd = next((e for e in evs if e["kind"] == "round"
                        and e.get("round_id") == rid), None)
            base = (rnd or {}).get("head") or ""
            n = len(gitio.commits_touching(watch, base, self.root)) if base else 0
            if n >= self.FIX_STUCK:
                out[f["id"]] = f"最后一次 OPEN 后已有 {n} 个提交，都没有改到它的位置"
        return out

    def _plan_of(self, r: dict) -> dict | None:
        """一轮的 plan.json（解析过）；不在或读不出返回 None。按轮次缓存。"""
        rid = r.get("round_id") or ""
        if rid not in self._plan_cache:
            out: dict | None = None
            pp = self.root / (r.get("plan_path") or "")
            if pp.is_file():
                try:
                    out = json.loads(pp.read_text(encoding="utf-8"))
                except (OSError, ValueError):
                    out = None
            self._plan_cache[rid] = out
        return self._plan_cache[rid]

    def _round_planned(self, r: dict) -> set[tuple[str, str]] | None:
        """一轮的 plan 给每个角色安排的（角色，位置）；plan 不在读不到返回 None。"""
        plan = self._plan_of(r)
        if plan is None:
            return None
        return {(role, loc) for role, pr in (plan.get("prompts") or {}).items()
                for loc in ((pr or {}).get("positions") or [])}

    def _planned_under_current_rules(self, r: dict) -> bool:
        """这一轮是不是在现行规则下开的（plan.json 记的规则指纹 = 当前指纹）。"""
        return (self._plan_of(r) or {}).get("rules") == self.rules_fingerprint()

    def _plan_time_blobs(self, r: dict) -> dict[str, str] | None:
        """一轮开轮时的「依赖键 → blob」，取自该轮 plan.json（位置、条目、代码集）。

        收尾豁免的边界：verdict 的依据在最后一个洁净轮开轮时没变，才算数。
        """
        plan = self._plan_of(r)
        if plan is None:
            return None
        try:
            out = dict(plan.get("entries") or {})
            out.update(plan.get("code_set") or {})
            out.update({f"{r.get('unit')}:{p['id']}": p.get("blob") or ""
                        for p in (plan.get("positions") or [])})
        except (AttributeError, KeyError, TypeError):    # plan 的形状不对：不豁免
            return None
        return out

    def _uncovered_stuck(self, doc: str, key: str, state: dict) -> dict[str, int]:
        """同一（角色，位置）最近连续几个有派发的轮里「被安排了却没拿到有效 verdict」。

        「位置没有有效 verdict → 重判」是必要的（内容变了要重判），但评审者连续几轮都在
        同一位置写出无效行或漏判时，再开一轮只会重复：这时要停下查原因，不是继续烧 token。

        只数 plan 给这个角色安排了这个位置的轮。位置本来就覆盖着、那一轮没安排它，不算：
        旧判据把「没安排」也数成「没拿到」，位置在几轮部分轮之后被修复提交改掉，立刻误刹
        （2026-12-05 D01 body-ch12：§1.3 在 r15–r17 都没安排，r17 之后被改，报「连续 3 轮
        没拿到 verdict」）。遇到没安排它的轮、或它给过有效 verdict 的轮即停——之后的失效
        只是因为内容变了，正常重判即可。

        RETRACTED 与 RESOLVED 同样算有效 verdict：它不给覆盖（位置要等下一轮的 OK），但它是
        被准入规则接受的判断。不算它的话，主对话登记反驳后评审者照做的
        「OPEN → OPEN → RETRACTED → OK」会在 OK 之前那一轮被判停滞（2026-12-04 夹具 12.56e）。
        """
        want = {(r, p) for r, ps in state["uncovered"].items() for p in ps}
        if not want:
            return {}
        evs = self.events()
        p3o = self._p3_open_seq(evs, self._finding_levels(doc))
        rounds = [e for e in evs if e["kind"] == "round" and e.get("doc") == doc
                  and e.get("unit") == key]
        # 每个位置各走一遍：有派发的轮与「本轮给过的有效 verdict」按轮缓存，一轮只扫一遍账本
        dispatched = {e.get("round_id") for e in evs if e["kind"] == "dispatch"}
        good_of: dict[str, set[tuple[str, str]]] = {}

        def good(rid: str) -> set[tuple[str, str]]:
            if rid not in good_of:
                good_of[rid] = {(e.get("role"), e.get("location")) for e in evs
                                if e["kind"] == "verdict" and e.get("round_id") == rid
                                and not e.get("void")
                                and (e.get("verdict") in ("OK", "RESOLVED", "RETRACTED")
                                     or e["seq"] in p3o)}
            return good_of[rid]

        out: dict[str, int] = {}
        for w in want:
            n = 0
            for r in reversed(rounds):
                rid = r["round_id"]
                if rid not in dispatched:
                    continue
                planned = self._round_planned(r)
                if planned is not None and w not in planned:
                    break           # 这一轮没安排它：此前它是覆盖着的（plan 读不到就照旧数）
                if w in good(rid):
                    break           # 给过有效 verdict；之后失效只是因为内容变了
                n += 1
                if n >= self.UNCOVERED_STUCK:
                    out[f"{w[0]}:{w[1]}"] = n
                    break
        return out

    def _skipped_blocking(self, doc: str, key: str, state: dict) -> dict[str, int]:
        """漏判的未决阻断 finding：{finding id: 最近连续几轮被安排给提出者却没有有效处置行}。

        「漏判」= 那一轮安排了提出者判这个位置，它的报告里却没有这条 finding 的处置行
        RESOLVED / OPEN / RETRACTED（漏写，或写了被判行级无效）。位置的覆盖看不出这种漏判：
        同一位置另一条 finding 的 RESOLVED 就让位置有了有效 verdict。于是 next 给「已有决策，
        可重判」，plan 的零新增闸只看位置、报「上一轮零新增」拒绝开轮——两边永久打架
        （2026-12-05 收尾压测 300 回合的 42 个 ENGINE_ERROR 全是它；D01 outline-ch12 §2.1 的
        三条同源 finding 就是这种形状）。漏掉的处置行本身是活：plan 不为它判空转，next 点名补判。

        只数这条 finding 最近一次被报出 / 作者改级 / 作者 defer **之后**的轮（那之前它还不是
        现在的阻断项，或已 defer）；报出它的那一轮自带 OPEN 行，算答复。不带 finding id 的
        OPEN 行（`- 位置 OPEN — 依据: …`）算对那个位置上提出者每条 finding 的答复。作废报告里
        写对的处置行也算答复——这里数的是「评审者理没理这条 finding」，报告作废另有刹车。
        没派发的轮跳过；plan.json 读不到的轮不知道安排了什么，不数——上一轮就读不到时
        plan 本来就不判空转，两边仍一致。

        只在位置已覆盖时才有意义（`next_action` 的 `_skipped_next`）：位置未覆盖时走得到
        「未覆盖 → 重判」，由位置的漏判刹车（`_uncovered_stuck`）负责。
        """
        evs = self.events()
        rounds = [e for e in evs if e["kind"] == "round" and e.get("doc") == doc
                  and e.get("unit") == key]
        if not rounds or not state["open_blocking"]:
            return {}
        skel = {e["seq"] for e in evs if e["kind"] == "dispatch" and is_skeleton_dispatch(e)}
        want = {f["id"] for f in state["open_blocking"]}
        seqs = [r.get("seq", 0) for r in rounds]
        born: dict[str, int] = {}          # finding → 它最近一次报出 / 改级 / defer 之前已开的轮数
        answered: dict[tuple[str, str], set[str]] = {}     # (轮, finding) → 写了处置行的角色
        open_locs: set[tuple[str, str, str]] = set()       # (轮, 角色, 位置)：不带 finding id 的 OPEN
        for e in evs:
            fid = e.get("finding_id")
            if e["kind"] == "verdict":
                if fid:
                    answered.setdefault((e.get("round_id"), fid), set()).add(e.get("role"))
                elif e.get("verdict") == "OPEN":
                    open_locs.add((e.get("round_id"), e.get("role"), e.get("location")))
                continue
            if fid not in want or e.get("doc") != doc:
                continue
            if e["kind"] == "finding" and e.get("dispatch") not in skel:
                born[fid] = sum(1 for s in seqs if s < e.get("seq", 0))
            elif e["kind"] in ("reclassify", "author-defer"):
                born[fid] = max(born.get(fid, 0), sum(1 for s in seqs if s < e.get("seq", 0)))
        dispatched = {e.get("round_id") for e in evs if e["kind"] == "dispatch"}
        unit_roles = {r.name for r in self.unit_for(doc, key).roles}
        out: dict[str, int] = {}
        for f in state["open_blocking"]:
            who = unit_roles if f["by"] == "author" else {f["by"]}
            n = 0
            for i in range(len(rounds) - 1, born.get(f["id"], 0) - 1, -1):
                r = rounds[i]
                rid = r["round_id"]
                if rid not in dispatched:
                    continue                  # 没派发的轮：跳过
                if ((answered.get((rid, f["id"]), set()) & who)
                        or any((rid, w, f["location"]) in open_locs for w in who)):
                    break                     # 那一轮提出者写了它的处置行
                planned = self._round_planned(r)
                if planned is None:
                    break                     # 不知道那一轮安排了什么：不数
                if not any((w, f["location"]) in planned for w in who):
                    break                     # 那一轮没安排：不算它漏判
                n += 1
            if n:
                out[f["id"]] = n
        return out

    def _skipped_lifted(self, doc: str, last: dict) -> str:
        """漏判刹车解除的条件：'' = 没解除；'作者指令' = 上一轮之后有作者事件；
        '重判' = 开轮之后规则变了（工具批次：提示模板、模型要求都可能因此不同）。

        主对话重新登记 decide、或提交一次改动，都不解除：否则「登记 → 开轮 → 又漏判」
        可以由主对话自己无限重复（与争议状态「再登记一次也不放行」同向）。
        """
        if self._author_events_since(doc, last):
            return "作者指令"
        if not self._planned_under_current_rules(last):
            return "重判"
        return ""

    def _skipped_stuck_why(self, doc: str, stuck: dict[str, int]) -> str:
        """漏判刹车的说明：next 的 stalled 与 plan 的拒绝是同一句话（plan 拒绝就按它的话处理）。"""
        detail = "、".join(f"{fid}（连续 {n} 轮）" for fid, n in stuck.items())
        return (f"未决阻断 finding {detail} 被安排给提出者，它却没有给出有效处置行"
                "（RESOLVED / OPEN / RETRACTED：没写，或写了被判无效）：再开一轮只会重复漏判。"
                "查上一份报告（preflight / result 会点名漏写的 finding），换模型或修提示。"
                "出口只有两条：作者 `author --act resolve / defer` 给去向；或作者下一条消息后"
                f"登记一次作者事件（`python3 -m tools.wf author --act read --mid <作者消息 id> "
                f"--doc {doc} --result not-read`），next 会给 `plan 作者指令`"
                "（工具批次之后规则指纹变了，同样解除）")

    def _round_stale(self, plan: dict) -> str:
        """这一轮的 plan 相对现在是否已经过期；没过期返回空串。"""
        if not plan:
            return "的 plan.json 已不在"
        try:
            if plan.get("rules") != self.rules_fingerprint():
                return "开轮后规则变了（工具批次）"
            for per_role in (plan.get("read_shas") or {}).values():
                for path, sha in per_role.items():
                    fp = self.root / path
                    if not fp.is_file():
                        return "的必读文件已不在"
                    if hashlib.sha256(fp.read_bytes()).hexdigest() != sha:
                        return "开轮后必读内容变了"
        except OSError:
            return "的必读文件读不到"
        return ""

    # -- nonce 反查与弃轮回收 -------------------------------------------------
    def unregistered_sessions(self, round_id: str) -> list[str]:
        ev = self.round_event(round_id)
        ids = []
        for sid in self.hy.sessions_mentioning(ev["nonce"], ev["at_ms"] - 60_000):
            s = self.hy.load_session(sid)
            if s is None or not s.is_subagent:
                continue
            if any(e["kind"] == "dispatch" and e.get("session") == s.id
                   for e in self.events()):
                continue
            ids.append(sid)
        return ids

    def recover(self, round_id: str) -> list[dict]:
        """弃轮回收：本轮 nonce 下有派发、没登记的子会话，把它写出的报告照常入账。"""
        ev = self.round_event(round_id)
        out: list[dict] = []
        for sid in self.unregistered_sessions(round_id):
            s = self.hy.load_session(sid)
            if s is None:
                continue
            written = [c for c in s.calls if c.tool == "write" and c.path
                       and f"/{round_id}/reports/" in c.path]
            if not written:
                continue
            # 找出它对应的角色：输出路径以 <role>.md 结尾
            role = Path(written[-1].path).stem
            if role not in ev["roles"]:
                continue
            out.append(self.result(round_id, role, written[-1].path, sid))
        return out

    def ledger_anchor(self) -> dict:
        """账本是否全部在 git 历史里。只追加核验走的是 git 历史：账本从未提交时它什么都不核验，
        「只追加不是靠自觉」这句话就不成立——尾删、重编号改写都不可见，证据也只在一块磁盘上。
        已有提交、但之后又追加了事件，同样算未入库（那些事件还没被任何历史核验过）。
        不参与单元的 converged；`progress` 显示它，作者终审 pass 要求它。
        """
        import subprocess as _sp
        total = len(self.events())
        errs = list(getattr(self, "_ledger_errs", None) or [])
        if any("还没有任何提交" in e or "不是只追加" in e for e in errs):
            # 未入库的状态可能在同一次会话里被提交掉（或又追加了事件）：重查，不沿用初始化时的结论
            errs = ledger.verify_append_only(self.ledger_dir, self.root)
            self._ledger_errs = errs
        if any("还没有任何提交" in e for e in errs):
            return {"anchored": False, "events": total, "committed_events": 0,
                    "detail": f"账本从未提交，{total} 个事件只存在于工作区（只追加核验未生效）"}
        if any("不是只追加" in e for e in errs):
            return {"anchored": False, "events": total, "committed_events": -1,
                    "detail": "工作区账本相对最后一次提交不是只追加"}
        if errs:
            return {"anchored": False, "events": total, "committed_events": -1,
                    "detail": "；".join(errs[:2])}
        try:
            rel = str((self.ledger_dir / ledger.EVENTS).resolve().relative_to(self.root.resolve()))
            blob = _sp.run(["git", "show", f"HEAD:{rel}"], cwd=self.root, capture_output=True)
            committed = blob.stdout.count(b"\n") if blob.returncode == 0 else 0
        except Exception:
            committed = 0
        if committed != total:
            return {"anchored": False, "events": total, "committed_events": committed,
                    "detail": f"账本有 {total - committed} 个事件还没提交（已提交 {committed} 个）"}
        return {"anchored": True, "events": total, "committed_events": total, "detail": "已全部提交"}

    def _round_sessions(self, ev: dict) -> list:
        out = []
        for sid in self.hy.sessions_mentioning(ev["nonce"], ev["at_ms"] - 60_000):
            s = self.hy.load_session(sid)
            if s is not None and s.is_subagent:
                out.append(s)
        return out

    def _find_session(self, ev: dict, role: str) -> str:
        """首条消息与本轮引子（旧轮：整份提示）逐字一致的子会话 id；必须恰好一个。"""
        plan_bytes = (self.root / ev["plan_path"]).read_bytes() if ev.get("plan_path") else b""
        plan = json.loads(plan_bytes.decode("utf-8")) if plan_bytes else {}
        want = self._wanted_first(ev, plan, role)
        hits = [s for s in self._round_sessions(ev) if self._first_user_text(s) == want]
        if len(hits) == 1:
            return hits[0].id
        if not hits:
            raise EngineError(
                f"没有找到首条消息与本轮引子逐字一致的子会话（角色 {role}）。"
                f"先跑 dispatch-check --round {ev['round_id']} 看派发是否走样；确实要用某个会话就显式给 --session")
        raise EngineError(f"有 {len(hits)} 个子会话的首条消息与本轮引子一致"
                          f"（{', '.join(h.id for h in hits)}）：用 --session 指定要登记的那一个")

    def _wanted_first(self, ev: dict, plan: dict, role: str) -> str:
        boot = (ev.get("bootstrap_shas") or {}).get(role)
        if boot:
            return (plan["prompts"][role].get("bootstrap") or "").strip()
        return (self.root / plan["prompts"][role]["path"]).read_text(encoding="utf-8").strip()

    def preflight(self, round_id: str, role: str, report_path: str = "") -> dict:
        """评审者自检（只读，不写账本）：按登记时的同一套规则评估「本轮、本角色、尚未登记」
        的子会话。会话按首条消息逐字匹配找到，评审者不需要知道自己的 session id。

        把「写完上千万 token 才被告知作废」变成「结束前跑一条命令、按提示补读/改行」。
        它不给任何豁免：`result` 登记时重新跑同一套规则。
        """
        ev = self.round_event(round_id)
        if role not in ev["roles"]:
            raise EngineError(f"{role} 不在本轮角色里")
        plan_bytes = (self.root / ev["plan_path"]).read_bytes() if ev.get("plan_path") else b""
        plan = json.loads(plan_bytes.decode("utf-8")) if plan_bytes else None
        if plan is None:
            raise EngineError("缺 plan.json")
        want = self._wanted_first(ev, plan, role)
        registered = {e.get("session") for e in self.events()
                      if e["kind"] == "dispatch" and e.get("round_id") == round_id}
        mine, other = [], []
        for s in self._round_sessions(ev):
            if s.id in registered:
                continue
            (mine if self._first_user_text(s) == want else other).append(s)
        out = {"round": round_id, "role": role, "ok": False, "problems": [], "checks": {}}
        if not mine:
            out["session_found"] = False
            out["problems"].append(
                "没有找到首条消息与本轮引子逐字一致的子会话"
                + (f"；有 {len(other)} 个提到本轮 nonce 但首条消息不符的会话——派发时多写/漏写了字符，"
                   "这个会话的报告会被作废" if other else ""))
            return out
        sess = mine[-1]
        out["session_found"] = True
        out["session"] = sess.id
        checks = out["checks"]
        checks["later_user_messages"] = len(sess.later_user_messages)
        rel = report_path or plan["prompts"][role]["out"]
        rp = self.root / rel
        if not rp.is_file():
            # 报告尚未写出时，先报会话侧问题，方便提前补读
            if sess.later_user_messages:
                out["problems"].append(f"首条之后有 {len(sess.later_user_messages)} 条非合成 user 消息"
                                       "（无法补救，报告会被作废）")
            reads, _gaps, rr = self._read_receipt(ev, plan, role, sess)
            checks["reads"] = reads
            out["problems"] += list(rr)
            forbidden = self._forbidden_reads(sess, str(self.root / plan["prompts"][role]["out"]))
            checks["forbidden"] = forbidden
            if forbidden:
                out["problems"].append("读了禁读集：" + "; ".join(forbidden[:3])
                                       + "（无法补救，报告会被作废；如实结束，不要删改任何东西）")
            tier = self._tier_ok(sess, getattr(sess, "started_ms", None))
            checks["tier"] = ("合格" if tier[0] else tier[1]) if tier is not None else "未判定"
            if tier is not None and not tier[0]:
                out["problems"].append(tier[1] + "（无法补救，报告会被作废）")
            out["problems"].append(f"报告还没写到 {plan['prompts'][role]['out']}")
            out["ok"] = False
            return out
        # 报告已落盘：直接复用 _evaluate()，保证 preflight 与 result 是完全同一套规则
        ev_res = self._evaluate(round_id, role, rel, sess.id)
        checks["reads"] = ev_res["reads"]
        checks["forbidden"] = ev_res["forbidden"]
        tier = ev_res["tier"]
        checks["tier"] = ("合格" if tier[0] else tier[1]) if tier is not None else "未判定"
        checks["content_from_session"] = not any("不一致" in x or "不是该 session 产出" in x
                                                 for x in ev_res["reasons"])
        out["problems"] += list(ev_res["reasons"])
        if ev_res["invalid_lines"]:
            out["problems"].append("以下 verdict 行无效（不计覆盖；改好再结束）：")
            out["problems"] += ["  · " + x for x in ev_res["invalid_lines"]]
        judged = {ve["location"] for ve in ev_res["_prepared"]["verdict_events"]}
        missing = [x for x in plan["prompts"][role]["positions"] if x not in judged]
        if missing:
            out["problems"].append("这些必判位置还没有有效的 verdict 行：" + "、".join(missing))
        if ev_res["_prepared"]["skipped"]:
            # 位置级的核对看不出来：同位置另一条 finding 的 RESOLVED 已让位置「有有效 verdict 行」
            out["problems"].append(
                "你对这些未决阻断 finding 没有写任何一行（每条都要写：修好了 RESOLVED、仍成立 OPEN；"
                "同一位置有多条时逐条写）："
                + "、".join(ev_res["_prepared"]["skipped"]))
        out["ok"] = not out["problems"]
        return out

    def dispatch_check(self, round_id: str) -> dict:
        """派发后立刻核对（只读）：本轮每个角色是否已有首条消息逐字一致的子会话、
        模型是否同档、必读读到多少。首条消息差一个空格这种派发错误，在成本还小的时候就能发现。"""
        ev = self.round_event(round_id)
        plan_bytes = (self.root / ev["plan_path"]).read_bytes() if ev.get("plan_path") else b""
        plan = json.loads(plan_bytes.decode("utf-8")) if plan_bytes else None
        if plan is None:
            raise EngineError("缺 plan.json")
        sessions = self._round_sessions(ev)
        roles = []
        for role in ev["roles"]:
            want = self._wanted_first(ev, plan, role)
            hits = [s for s in sessions if self._first_user_text(s) == want]
            item = {"role": role, "found": bool(hits), "problems": []}
            if hits:
                s = hits[-1]
                item["session"] = s.id
                if s.later_user_messages:
                    item["problems"].append(f"首条之后有 {len(s.later_user_messages)} 条非合成 user 消息")
                tier = self._tier_ok(s, getattr(s, "started_ms", None))
                if tier is not None and not tier[0]:
                    item["problems"].append(tier[1])
                forbidden = self._forbidden_reads(s, str(self.root / plan["prompts"][role]["out"]))
                if forbidden:
                    item["problems"].append("读了禁读集：" + "; ".join(forbidden[:2]))
                reads, _gaps, rr = self._read_receipt(ev, plan, role, s)
                item["read_coverage"] = {Path(k).name: f"{v:.0%}" for k, v in reads.items()}
                item["problems"] += [x for x in rr if "在本轮开始后变了" in x or "不存在" in x]
            roles.append(item)
        claimed = {id(s) for role in ev["roles"]
                   for s in sessions
                   if self._first_user_text(s) == self._wanted_first(ev, plan, role)}
        unmatched = [{"session": s.id, "first_80": s.first_prompt.strip()[:80]}
                     for s in sessions if id(s) not in claimed]
        return {"round": round_id, "roles": roles, "unmatched_sessions": unmatched}

    def brief(self, doc: str, key: str) -> dict:
        """verify 的紧凑视图：只留下一步用得上的东西。完整状态仍用 `verify`（--full）。"""
        st = self.verify(doc, key)
        unit = self.unit_for(doc, key)

        def short(f: dict) -> dict:
            return {"id": f["id"], "level": f["level"], "by": f["by"], "location": f["location"],
                    "claim": f["claim"][:90], "state": f["state"]}

        return {
            "unit": key, "converged": st["converged"],
            "clean_rounds": f"{st['clean_rounds']}/{st['clean_rounds_required']}",
            "uncovered": {r: p for r, p in st["uncovered"].items() if p},
            "uncovered_count": sum(len(p) for p in st["uncovered"].values()),
            "required_positions": [p.id for p in self.view(doc, key).required()],
            "open_blocking": [short(f) for f in st["open_blocking"]],
            "open_p3": [short(f) for f in st["open_p3"]],
            "open_p3_all": len(st["open_p3_all"]), "backlog": len(st["backlog"]),
            "missing_dispatches": st["missing_dispatches"], "gates_missing": st["gates_missing"],
            "contested": st["contested"], "high_frequency": st["high_frequency"],
            "upstream": st["upstream"], "clean": st["clean"], "head": st["head"][:12],
            "ledger": st["ledger"],
        }

    def handover(self, doc: str) -> str:
        """给新主会话的冷启动简报（纯文本，几 KB）：状态表 + 下一步 + 未决阻断逐条。
        主会话的上下文越长越贵——实测两个长命主会话平均上下文 45 万 token、占总 token 的 64%；
        每个单元（或每几轮）换一个新会话、只读这份简报，是最省钱的办法。"""
        pr = self.progress(doc)
        nxt = self.next_action(doc)
        L = [f"wf handover — {doc}   HEAD {gitio.head(self.root)[:12]}   规则指纹 {self.rules_fingerprint()}",
             ("⚠ 草稿账本：模型档位不限，这里的「收敛」不是完成证据；终审只认正式账本"
              if self.draft else f"账本：{self.ledger_anchor()['detail']}"), "",
             f"{'unit':14s} {'state':20s} {'轮':>3s} {'派发':>4s} {'作废':>4s} {'阻断':>4s} {'P3':>4s} {'未覆盖':>5s}  门未过"]
        for key, u in pr["units"].items():
            st = self.verify(doc, key)
            L.append(f"{key:14s} {u['state']:20s} {u['rounds']:3d} {u['dispatches']:4d} {u['void']:4d} "
                     f"{u['open_blocking']:4d} {len(st['open_p3']):4d} {u['uncovered']:5d}  "
                     f"{','.join(u['gates_missing']) or '-'}")
        L += ["", "下一步（next）：", "  " + json.dumps(nxt, ensure_ascii=False)]
        blocking = []
        for key in pr["units"]:
            for f in self.verify(doc, key)["open_blocking"]:
                blocking.append(f"  [{key}] {f['id']} [{f['level']}] {f['location']} — {f['claim'][:100]}")
        L += ["", "未决阻断（P0–P2，逐条给去向）："] + (blocking or ["  （无）"])
        L += ["", "固定规则见 tools/wf/README.md。要点：",
              "  · 派发：首条消息逐字用 next 给出的 bootstrap；不要读提示文件。派完跑 dispatch-check。",
              "  · 登记：result；评审者结束前应自己跑过 preflight。",
              "  · 开轮起因只有 首次/重判/作者指令；plan 拒绝就按它的话处理，不要换起因硬开。",
              "  · 在飞轮次期间不改 tools/wf、prompt/、briefs；修复只动产品文件，修完提交、跑门、verify。",
              "  · 单元收敛后把账本一并提交（git add 账本目录/events.jsonl）：只追加核验走 git 历史。",
              "  · 换会话：一个单元（或连续十几轮之后）换一个新主会话，只读本简报；"
              "夜间无人时用主管会话按单元另起工作会话（prompt/resume/README.md）。"]
        return "\n".join(L) + "\n"

    # -- decide -------------------------------------------------------------
    @_stamps_converged
    def decide(self, round_id: str, decisions: list[dict]) -> dict:
        ev = self.round_event(round_id)
        state = self.verify(ev["doc"], ev["unit"])
        open_ids = {f["id"] for f in state["open_blocking"]}
        got = [d.get("finding_id") for d in decisions]
        errs: list[str] = []
        missing = sorted(open_ids - set(got))
        extra = sorted(set(got) - open_ids)
        if missing:
            errs.append("修复决策漏项：" + ", ".join(missing))
        if extra:
            errs.append("给了不属于未决阻断项的去向：" + ", ".join(extra))
        if len(got) != len(set(got)):
            errs.append("同一个 finding 给了多次去向")
        checked: list[dict] = []
        for d in decisions:
            if d.get("finding_id") not in open_ids:
                continue
            disp = d.get("disposition")
            by_author = self._finding_by(ev["doc"], d.get("finding_id")) == "author"
            if disp == "FIX":
                if not str(d.get("detail", "")).strip():
                    errs.append(f"{d['finding_id']} 标了 FIX 却没写改哪里、怎么改")
                checked.append(d)
            elif disp == "ADJUDICATE" and by_author:
                # 评审者无权替作者撤回（_retract_blocked）：登记了反驳也没有人能据此撤回，
                # next 会叫开轮、评审者照模板写的 RETRACTED 又被拒，plan 随后被空转闸拒绝——
                # 两边永久打架（2026-12-04 第四辑自查）。作者的 finding 只有两条路：修掉，或交回作者。
                errs.append(f"{d['finding_id']} 是作者的 finding：评审者不能替作者撤回，反驳没有对象——"
                            f"修掉并提交（FIX）；认为它不成立，用 ESCALATE 交回作者")
            elif disp == "ADJUDICATE":
                fb = next((x for x in state["open_blocking"] if x["id"] == d["finding_id"]), {})
                pts, perrs = self._check_rebuttal(
                    d.get("points") or [], fid=d.get("finding_id") or "",
                    location=fb.get("location") or "",
                    path=self._finding_path(ev["doc"], d.get("finding_id") or ""))
                errs += [f"{d['finding_id']}：{x}" for x in perrs]
                checked.append({**d, "points": pts})
            elif disp == "ESCALATE":
                f = next(x for x in state["open_blocking"] if x["id"] == d["finding_id"])
                if d.get("blocker") in BLOCKERS:
                    checked.append(d)
                elif by_author or self._failed_fix(ev["doc"], f):
                    checked.append(d)       # 作者的 finding：不同意就直接交回作者，不必先修一次
                else:
                    errs.append(
                        f"{d['finding_id']} 首见就 ESCALATE：须先有一次修复提交被判 OPEN，"
                        f"或属于枚举的阻断类型 {BLOCKERS}")
            else:
                errs.append(f"{d['finding_id']} 的去向只能是 FIX / ADJUDICATE / ESCALATE")
        if errs:
            raise EngineError("；".join(errs))
        e = ledger.append(self.ledger_dir, "decide", round_id=round_id, doc=ev["doc"],
                          unit=ev["unit"], decisions=checked,
                          head=gitio.head(self.root),
                          at_ms=int(time.time() * 1000))
        vv = self.view(ev["doc"], ev["unit"])
        own_locs = {p.id for p in vv.positions} | set(vv.entries)
        cross = [f for f in state["open_blocking"] if f.get("location") not in own_locs]
        # 命令反驳点没跑通（rc≠0）不拦登记——反驳成不成立由评审者核验——但要当场告诉主对话：
        # 评审者在下一轮提示里看得到这个 rc，多半不认这条反驳，白跑一轮又回到 OPEN。
        failed = [f"{d['finding_id']}：{str(p.get('value', ''))[:60]}（rc={p.get('rc')}）"
                  for d in checked if d.get("disposition") == "ADJUDICATE"
                  for p in d.get("points") or []
                  if p.get("kind") == "cmd" and p.get("rc", 0) != 0]
        return {"seq": e["seq"], "decisions": len(checked), "failed_points": failed,
                "cross_unit": [{"id": f["id"], "location": f["location"]} for f in cross]}

    def _finding_path(self, doc: str, fid: str) -> str:
        path = ""
        for e in self.events():
            if e["kind"] == "finding" and e.get("doc") == doc and e.get("finding_id") == fid:
                path = e.get("path") or ""
        return path

    def _check_rebuttal(self, points: list[dict], fid: str = "", location: str = "",
                        path: str = "") -> tuple[list[dict], list[str]]:
        """反驳点必须结构化、可核验、并且**指向这条 finding**：C 锚点可解析、契约条款在规则文件里、
        命令可重跑且写明 finding id / 位置 id / 所在文件路径。"""
        errs: list[str] = []
        out: list[dict] = []
        if not points:
            return out, ["ADJUDICATE 至少要有一条可核验的反驳点"]
        for p in points:
            kind, value = p.get("kind"), str(p.get("value", "")).strip()
            if kind == "C":
                m = re.match(r"^(.+?):([A-Za-z_]\w*)$", value)
                if not m or not (self.root / m.group(1)).is_file():
                    errs.append(f"C 锚点不可解析：{value}")
                    continue
                if m.group(2) not in (self.root / m.group(1)).read_text(encoding="utf-8", errors="replace"):
                    errs.append(f"C 锚点的符号 {m.group(2)} 不在 {m.group(1)} 里")
                    continue
                out.append({"kind": kind, "value": value})
            elif kind == "contract":
                m = re.match(r"^(prompt/[^#]+)#(.+)$", value)
                if not m or not (self.root / m.group(1)).is_file():
                    errs.append(f"契约条款须写成 <prompt/ 下的规则文件>#<条款原文>：{value}")
                    continue
                if m.group(2) not in (self.root / m.group(1)).read_text(encoding="utf-8"):
                    errs.append(f"条款「{m.group(2)[:30]}」不在 {m.group(1)} 里")
                    continue
                out.append({"kind": kind, "value": value})
            elif kind == "cmd":
                # 反驳点必须指向这条 finding：`cmd: true` 这类恒真命令谁都能过——
                # 主对话登记空反驳、评审者照撤，两方就结清了一条阻断级 finding（2026-12-05 复验）。
                # rc 判据拦不住它（true 的 rc=0），拦的是相关性。C/契约两类天然指向具体文件，不另查。
                toks = [t for t in (fid, location, location.split("#", 1)[-1], path) if t]
                if toks and not any(t in value for t in toks):
                    errs.append("cmd 反驳点必须指向这条 finding（命令里写明 finding id "
                                + (fid or "…") + "、位置 " + (location or "…")
                                + " 或它所在文件的路径）：" + value[:80])
                    continue
                r = subprocess.run(value, shell=True, cwd=self.root, capture_output=True,
                                   text=True, timeout=120)
                out.append({"kind": kind, "value": value, "rc": r.returncode,
                            "output_sha": hashlib.sha256(r.stdout.encode()).hexdigest()[:16]})
            else:
                errs.append(f"反驳点的 kind 只能是 C / contract / cmd：{p}")
        return out, errs

    def _failed_fix(self, doc: str, f: dict) -> bool:
        """有过一次修复提交、且提交后的内容被提出者判 OPEN。"""
        opens = [e for e in self.events()
                 if e["kind"] == "verdict" and e.get("finding_id") == f["id"]
                 and e.get("verdict") == "OPEN"]
        if len(opens) < 2:
            return False
        first, last = opens[0], opens[-1]
        return first["deps"] != last["deps"] and last.get("round_id") != first.get("round_id")

    def _last_decision(self, doc: str, key: str, fid: str) -> dict | None:
        """该单元最近一次覆盖这条 finding 的修复决定（没有返回 None）。

        只看最后一次 OPEN 之后的决定：位置变了之后旧决定不再代表当前意图。
        """
        opens = [e for e in self.events() if e["kind"] == "verdict"
                 and e.get("doc") == doc and e.get("finding_id") == fid
                 and e.get("verdict") == "OPEN" and not e.get("void")]
        floor = opens[-1].get("seq", 0) if opens else 0
        hit = None
        for e in self.events():
            if (e["kind"] != "decide" or e.get("doc") != doc or e.get("unit") != key
                    or e.get("seq", 0) <= floor):
                continue
            for d in e.get("decisions") or []:
                if d.get("finding_id") == fid:
                    hit = d
        return hit

    def _effective_decision(self, doc: str, key: str, fid: str) -> dict | None:
        """这条 finding 最近一次（最后一次 OPEN 之后的）决定；作者的 finding 上的 ADJUDICATE 不算。

        `decide` 现在拒绝它，但旧账本里可能有：评审者无权据此撤回，按「没给去向」处理——
        重新 decide（修掉，或 ESCALATE 交回作者）。
        """
        d = self._last_decision(doc, key, fid)
        if d and d.get("disposition") == "ADJUDICATE" and self._finding_by(doc, fid) == "author":
            return None
        return d

    def _decision_before_last_open(self, doc: str, key: str, fid: str) -> dict | None:
        """最后一次 OPEN **之前**给出的决定（没有返回 None）。

        用途：提出者在「已经收到决定」之后又对同一份内容写 OPEN —— ADJUDICATE 的反驳
        已经进过提示、内容一个字没变，这是争议，不是「还没决定」。没有这一条，
        decide→plan→OPEN→decide 会一直转（每轮只多一个 finding 事件，防空转闸拦不住）。
        """
        opens = [e for e in self.events() if e["kind"] == "verdict"
                 and e.get("doc") == doc and e.get("finding_id") == fid
                 and e.get("verdict") == "OPEN" and not e.get("void")]
        if not opens:
            return None
        ceiling = opens[-1].get("seq", 0)
        hit = None
        for e in self.events():
            if (e["kind"] != "decide" or e.get("doc") != doc or e.get("unit") != key
                    or e.get("seq", 0) >= ceiling):
                continue
            for d in e.get("decisions") or []:
                if d.get("finding_id") == fid:
                    hit = d
        return hit

    def _finding_unchanged_since_open(self, doc: str, f: dict, bm: dict[str, str]) -> bool:
        """这条 finding 指向的位置自它最后一次 OPEN 之后有没有变过（变过=False）。"""
        return not self._finding_location_changed(doc, f, bm)

    def _gate_stuck(self, doc: str, key: str, missing: list[str]) -> dict[str, int]:
        """同一份内容上连续失败的门：门不会因为重跑而变绿，重跑只会烧时间（qemu 一次 7 分钟）。

        只数「当前 binding 且与当前 head 相同」的连续失败：内容一改、规则一换，
        binding 就变，计数自然清零，不会误伤修好之后的第一次重跑。
        """
        v = self.view(doc, key)
        binding, _ = self._gate_binding(self.unit_for(doc, key), v)
        out: dict[str, int] = {}
        for name in missing:
            n = 0
            for e in reversed(self.events()):
                if (e["kind"] != "gate" or e.get("doc") != doc
                        or e.get("unit") != key or e.get("name") != name):
                    continue
                if e.get("binding") != binding or e.get("rc") == 0:
                    break
                n += 1
            if n >= 3:
                out[name] = n
        return out

    def _undone_fix_commits(self, doc: str, key: str) -> list[str]:
        """上一次修复决策里每个标 FIX 的 finding，之后必须有触及该位置的提交。

        窗口不是从 decide 算起，而是从该 finding **最后一次 OPEN** 的那一轮的 head 算起：
        先改对了再登记决策是正常顺序；要求决定之后再补一个提交，只会逼出空提交。
        修复后提出者仍判 OPEN、第二次标 FIX 时，窗口也从那次 OPEN 起算——旧实现一直用
        「第一次被报出」的那一轮，于是第二次 FIX 什么都不改也算已提交，next 不给 fix、
        反而再开一轮重判（2026-12-04 模拟器 S6 实测）。用 head 而不是时间戳：同一秒内的
        提交不会被误算进来。
        """
        evs = self.events()
        decides = [e for e in evs if e["kind"] == "decide" and e.get("doc") == doc
                   and e.get("unit") == key]
        if not decides:
            return []
        last = decides[-1]
        v = self.view(doc, key)
        bm = self.blobmap(doc)
        undone = []
        for d in last["decisions"]:
            if d.get("disposition") != "FIX":
                continue
            fid = d["finding_id"]
            loc = next((x["location"] for x in self._all_findings(doc, bm) if x["id"] == fid), None)
            recorded = next((e.get("path") for e in reversed(evs)
                             if e["kind"] == "finding" and e.get("finding_id") == fid), None)
            path = recorded or (v.location_path(loc) if loc else None)
            opens = [e for e in evs if e["kind"] == "verdict"
                     and e.get("doc") == doc and e.get("finding_id") == fid
                     and e.get("verdict") == "OPEN"]
            before = [e for e in opens if e.get("seq", 0) < last.get("seq", 0)] or opens
            valid = [e for e in before if not e.get("void")] or before
            rnd = next((e for e in evs if e["kind"] == "round"
                        and e.get("round_id") == (valid[-1] if valid else {}).get("round_id")), None)
            base = (rnd or {}).get("head") or last.get("head") or ""
            # code 单元的 finding 锚在 design 文档上，但修复通常落在 os/ 实现里：
            # 对 design 单元，触及 os/ 的提交也算触及该 finding 的落点。
            watch = [path] if path else []
            if path and self.unit_for(doc, key).kind == "design":
                watch.append("os")
            new_commits = gitio.commits_touching(watch, base, self.root) if (watch and base) else []
            if not path or not new_commits:
                undone.append(fid)
        return undone

    def _all_findings(self, doc: str, bm: dict[str, str]) -> list[dict]:
        """每条 finding 的当前状态，由它的提出者的有效 verdict 推出。

        骨架派发（没有结束标记就被登记）留下的 finding 事件不算 finding：那是占位行。
        新账本里 `result()` 不再为骨架追加事件；这里兜的是规则落地前已经入账的旧事件。
        """
        evs = self.events()
        skeletons = {e["seq"] for e in evs if e["kind"] == "dispatch" and is_skeleton_dispatch(e)}
        seen: dict[str, dict] = {}
        for e in evs:
            if e["kind"] == "finding" and e.get("doc") == doc and e.get("dispatch") not in skeletons:
                seen[e["finding_id"]] = dict(
                    id=e["finding_id"], level=e["level"], location=e["location"],
                    claim=e["claim"], fix=e["fix"], by=e["by"], unit=e["unit"],
                    state="open")
        by_role = {fid: f["by"] for fid, f in seen.items()}
        unit_roles = {}
        for fid, f in seen.items():
            try:
                unit_roles[fid] = {r.name for r in self.unit_for(doc, f["unit"]).roles}
            except Exception:
                unit_roles[fid] = set()
        for e in evs:
            if e["kind"] != "verdict" or e.get("doc") != doc or not e.get("finding_id"):
                continue
            fid = e["finding_id"]
            if fid not in seen:
                continue
            reporter = by_role.get(fid)
            allowed = {reporter} if reporter else set()
            if reporter == "author":
                allowed = unit_roles.get(fid, set())      # 作者退回的 finding 由本单元角色确认
            if e.get("role") not in allowed:
                continue          # 只有提出者（或作者 finding 的本单元角色）能改变它的状态
            if e.get("location") != seen[fid]["location"]:
                continue          # verdict 必须落在 finding 自己的位置上
            if not self._verdict_deps_current(doc, e.get("unit", ""), e.get("deps") or {}, bm):
                continue          # 依据集变了：这条 verdict 已过期
            if e.get("void") and e.get("verdict") != "OPEN":
                continue          # 作废派发的 OK / RESOLVED 不算数；OPEN 保留
            seen[fid]["state"] = {"OPEN": "open", "RESOLVED": "resolved",
                                  "RETRACTED": "retracted"}.get(e["verdict"], seen[fid]["state"])
            seen[fid]["round_id"] = e.get("round_id")
        for e in evs:
            if e["kind"] == "reclassify" and e.get("doc") == doc \
                    and e.get("finding_id") in seen:
                seen[e["finding_id"]]["level"] = e["level"]
            if e["kind"] == "author-resolve" and e.get("doc") == doc \
                    and e.get("finding_id") in seen:
                seen[e["finding_id"]]["state"] = "resolved"
        return list(seen.values())

    def blobmap(self, doc: str) -> dict[str, str]:
        """这篇文档所有单元、所有条目与位置的当前 blob，键形如 `<unit>:<位置>`、`fact#F1`。"""
        if doc not in self.docs:
            raise EngineError(f"未登记：{doc}")
        last_seq = max((e.get("seq", 0) for e in self.events()), default=0)
        stats = self._stat_sig([u.path for u in (self.unit_for(doc, k)
                                                for k in self.docs[doc])])
        bkey = (doc, last_seq, stats)
        for k in self.docs[doc]:
            u = self.unit_for(doc, k)
            if u.kind == "design":
                # 代码集变了（哪怕没提交）blobmap 也要重算
                bkey += tuple(sorted(self._code_set_blobs(doc, u).items()))
        if bkey in self._blobmap_cache:
            return self._blobmap_cache[bkey]
        bm: dict[str, str] = {}
        for k in self.docs[doc]:
            bm.update(self.view(doc, k).blobs)
        self._blobmap_cache[bkey] = bm
        return bm

    def _deps_current(self, deps: dict[str, str], bm: dict[str, str],
                      extra: dict[str, str] | None = None) -> bool:
        for k, blob in deps.items():
            if bm.get(k) == blob:
                continue
            if extra and extra.get(k) == blob:
                continue
            # 兼容旧 deps：纯位置键（如 §1.3）会被其他单元同名位置覆盖。
            # 若同 deps 已含限定键 <unit>:<k> 且其当前，则忽略该歧义纯键。
            if ":" not in k and "#" not in k:
                if any(dk.endswith(f":{k}") and bm.get(dk) == dv for dk, dv in deps.items()):
                    continue
                # 无限定键时，若该 blob 仍是文档内某单元同名位置的当前 blob，则接受。
                if any(bm.get(dk) == blob for dk in bm if dk.endswith(f":{k}")):
                    continue
            return False
        return True

    def _finding_location_changed(self, doc: str, f: dict,
                                  bm: dict[str, str],
                                  commit_probe: dict[str, bool] | None = None) -> bool:
        """finding 最后一次 OPEN 之后，它指向的位置是否真的变过。

        作者 2026-12-03 裁决：P3 必须当轮修掉，但修掉后不必再开一圈确认；已修 P3
        的 RESOLVED 因后续修复提交而签名过期，不算欠账。判据与 RESOLVED 的「位置
        已变」同源：位置 blob 变过即视为已处置；位置没变的 OPEN 仍是未决。
        design 单元的修复常落在 os/，也认 os/ 下的提交。
        """
        evs = self.events()
        opens = [e for e in evs if e["kind"] == "verdict"
                 and e.get("doc") == doc and e.get("finding_id") == f["id"]
                 and e.get("verdict") == "OPEN"]
        if not opens:
            return False
        last = opens[-1]
        deps = last.get("deps") or {}
        loc = f["location"]
        own_key = f"{f.get('unit')}:{loc}" if f.get("unit") else ""
        if own_key and own_key in deps:
            # 同名位置在不同单元里都是 §N.M；只认 finding 自己单元的限定键，
            # 否则别单元的 §N.M 会把本条误判成「位置已变」。
            keys = [own_key]
        else:
            keys = [k for k in deps if k == loc or k.endswith(":" + loc)]
        if keys and any(bm.get(k) != deps[k] for k in keys):
            return True
        try:
            unit = self.unit_for(doc, f.get("unit") or "")
        except Exception:
            return False
        rnd = next((e for e in evs if e["kind"] == "round"
                    and e.get("round_id") == last.get("round_id")), None)
        base = (rnd or {}).get("head") or ""
        if not base:
            return False

        def touches(paths: list[str]) -> bool:
            ck = "|".join(paths) + "@" + base
            if commit_probe is not None and ck in commit_probe:
                return commit_probe[ck]
            hit = bool(gitio.commits_touching(paths, base, self.root))
            if commit_probe is not None:
                commit_probe[ck] = hit
            return hit

        if unit.kind == "design" and touches(["os"]):
            return True
        # 旧账本里偶有 OPEN 不带位置 deps：退回「报出后有过触及产物的提交」。
        if not keys and touches([unit.path]):
            return True
        return False

    def _round_blobmap(self, key: str, v: View, rnd: dict | None) -> dict[str, str]:
        """最后真实轮 plan 里本单元各位置/条目的 blob。

        作者 2026-12-03 裁决：一轮结束时清掉本轮 P3 的修复提交会让该轮 verdict 的
        deps 过期；收敛只要求「连续两轮无 P0/P1/P2 + 当轮 P3 当轮清」，不要求最后
        一批 P3 再开确认轮。因此最后真实轮的 verdict 允许对回该轮 plan 记录的
        blob；门在修复后的当前内容上重跑，之后的任何改动都会使门过期。
        """
        if not rnd:
            return {}
        p = self.root / (rnd.get("plan_path") or "")
        if not p.is_file():
            return {}
        try:
            plan = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return {}
        out: dict[str, str] = {}
        for pos in plan.get("positions") or []:
            pid, blob = pos.get("id"), pos.get("blob")
            if pid and blob:
                out[f"{key}:{pid}"] = blob
                out[pid] = blob
        for k, blob in (plan.get("entries") or {}).items():
            if ":" in k and not k.startswith(f"{key}:"):
                continue          # 上游条目（outline/fact）不享受本轮 artifact 回退
            base = k.split(":", 1)[1] if k.startswith(f"{key}:") else k
            try:
                own = v.location_path(base) == v.unit.path
            except Exception:
                own = False
            if own and blob:
                out[k] = blob
                out[base] = blob
        return out

    # -- author -------------------------------------------------------------
    @_stamps_converged
    def author(self, act: str, mid: str, digest: str = "", doc: str = "",
               result: str = "", note: str = "", finding_id: str = "",
               level: str = "", reason: str = "", defer_until: str = "",
               defer_consequence: str = "") -> dict:
        """作者权力：read / reclassify / resolve。

        证据两条机械判据（提案 §4.6）：① 所引消息不属于子代理会话；② 消息正文在它创建的时刻
        之前没有出现在任何 agent 工具调用的输入里（堵「新建根会话把摘要串写进提示」）。
        拦不住经 Bash 启动 CLI 拼出来的消息，也拦不住直接写库——这两条写进了文档，不在这里。
        """
        msg = self.hy.user_message(mid)
        if not msg:
            raise EngineError(f"会话库里没有这条 user 消息：{mid}")
        if msg["is_subagent"]:
            raise EngineError("所引消息来自子代理会话——子代理提示可以被主对话编写，不能当作者证据")
        if msg.get("synthetic"):
            raise EngineError("所引消息是 harness 合成的（synthetic），不是作者输入")
        if digest and digest not in msg["text"]:
            raise EngineError("消息正文不含本次操作摘要串")
        frag = digest or msg["text"].strip()[:40]
        seen = self.hy.agent_inputs_mentioning(frag, msg["created_ms"])
        if seen:
            raise EngineError(
                "伪造嫌疑：所引消息的正文在它创建之前已出现在 agent 工具调用的输入里"
                f"（{seen[0]}）")
        if act == "reclassify":
            if level not in ("P0", "P1", "P2", "P3"):
                raise EngineError("level 必须是 P0/P1/P2/P3")
            if not finding_id or not any(f["id"] == finding_id
                                         for f in self._all_findings(doc, self.blobmap(doc))):
                raise EngineError(f"没有这条 finding：{finding_id}")
            if len(re.sub(r"\s+", "", reason)) < 20:
                raise EngineError("改级需要 ≥20 字符的理由")
            e = ledger.append(self.ledger_dir, "reclassify", doc=doc, finding_id=finding_id,
                              level=level, reason=reason, mid=mid)
            return {"seq": e["seq"], "finding_id": finding_id, "level": level}
        if act == "defer":
            if level not in ("P2", "P3"):
                raise EngineError("只有 P2/P3 可以 defer；P0/P1 只能修（作者 11-30 裁决）")
            if not finding_id or not defer_until.strip() or not defer_consequence.strip():
                raise EngineError("defer 需要 finding_id、defer-until 与 defer-consequence")
            target = next((f for f in self._all_findings(doc, self.blobmap(doc))
                           if f["id"] == finding_id), None)
            if target is None:
                raise EngineError(f"没有这条 finding：{finding_id}")
            if target["state"] != "open":
                raise EngineError(f"{finding_id} 不是未决 finding，不能 defer")
            if target["level"] != level:
                raise EngineError(
                    f"{finding_id} 的实际级别是 {target['level']}，不是 {level}；不能跨级 defer")
            ledger.append(self.ledger_dir, "author-defer", doc=doc, finding_id=finding_id,
                          defer_until=defer_until, consequence=defer_consequence,
                          reason=reason, mid=mid)
            return {"finding_id": finding_id, "defer_until": defer_until}
        if act == "resolve":
            if not finding_id or not reason.strip():
                raise EngineError("resolve 需要 finding_id 与非空理由")
            if not any(f["id"] == finding_id
                       for f in self._all_findings(doc, self.blobmap(doc))):
                raise EngineError(f"没有这条 finding：{finding_id}")
            e = ledger.append(self.ledger_dir, "author-resolve", doc=doc,
                              finding_id=finding_id, reason=reason, mid=mid)
            return {"seq": e["seq"], "finding_id": finding_id}
        if act == "read":
            if result not in ("pass", "veto", "not-read"):
                raise EngineError("result 只能是 pass / veto / not-read")
            if self.draft and result in ("pass", "veto"):
                raise EngineError("这是草稿账本（目录里有 DRAFT 标记）：它的评审用的是不限档位的模型，"
                                  "不作完成证据；终审 " + result + " 只能记在正式账本上")
            npath = Path(note) if note else None
            if npath is not None and not npath.is_absolute():
                npath = self.root / npath
            if result in ("pass", "veto") and (npath is None or not npath.is_file()
                                               or not npath.read_text(encoding="utf-8").strip()):
                raise EngineError(f"read {result} 需要非空的读者记录 --note")
            bm = self.blobmap(doc)
            backlog = [f for f in self._all_findings(doc, bm)
                       if f["state"] == "open" and f["level"] in ("P2", "P3")]
            deferred = self._deferred_ids(doc)
            p3 = [f for f in backlog if f["level"] == "P3"]
            for k in self.docs.get(doc, ()):       # 收尾提交没经评审：作者终审前看一眼
                tail = (self.verify(doc, k).get("tail") or {}).get("commits") or []
                if tail:
                    print(f"{k} 收尾提交（连续两轮只有 P3 之后修的，未经评审、主对话自查过）：")
                    for c in tail:
                        print(f"  {c}")
            print("终审清单（P2 逐条，P3 逐条）：")
            for f in backlog:
                mark = "已签 defer" if f["id"] in deferred else "未处置"
                print(f"  [{f['level']}] {f['id']} {f['location']} — {f['claim'][:50]}（{mark}）")
            retracted = self._retracted_blocking(doc)
            if retracted:
                print(f"已撤回的阻断级 finding（{len(retracted)} 条：未经修复即结清；反驳是否成立"
                      "引擎判不了，逐条过目）：")
                for f in retracted:
                    print(f"  [{f['level']}] {f['id']} {f['location']} — {f['claim'][:50]}（{f['by']}）")
                    for p in f["points"]:
                        rc = f"（rc={p['rc']}）" if p.get("kind") == "cmd" and "rc" in p else ""
                        print(f"      {p.get('kind')}: {str(p.get('value'))[:140]}{rc}")
                    if not f["points"]:
                        print("      （没有主对话登记的反驳：改级或旧规则下接受的撤回）")
            if result == "pass":
                not_conv = [k for k in self.docs.get(doc, ())
                            if not self.verify(doc, k)["converged"]]
                if not_conv:
                    raise EngineError("以下单元未收敛，不能 pass：" + ", ".join(not_conv))
                unhandled = [f for f in backlog if f["level"] == "P2" and f["id"] not in deferred]
                if unhandled:
                    raise EngineError(
                        "P2 未逐条处置，不允许 pass："
                        + ", ".join(f"{f['id']}({f['location']})" for f in unhandled)
                        + "；先修或 author --act defer（落 defer-until/defer-consequence）")
                # 内容都过关了，证据链必须进 git：只追加核验走的是 git 历史，
                # 账本没提交就等于没有核验过。这是终审的最后一道，不参与单元的 converged。
                anchor = self.ledger_anchor()
                if not anchor["anchored"]:
                    raise EngineError(
                        "账本没有全部提交进 git（" + anchor["detail"]
                        + "）：只追加核验对未提交的事件不生效，评审证据不在历史里；先提交账本再 pass")
            added = []
            if result == "veto":
                text = npath.read_text(encoding="utf-8") if npath else ""
                parsed = []
                for m in re.finditer(r"(?m)^\s*[-*]\s*\[(P[0-3])\]\s*(\S+)\s*—\s*(.+?)\s*—\s*(.+)$",
                                     text):
                    level_, loc, claim, fix = m.group(1), m.group(2), m.group(3), m.group(4)
                    unit = self.unit_for_location(doc, loc)
                    if unit is None:
                        raise EngineError(f"veto 记录里的位置 {loc} 不属于任何已登记的单元")
                    parsed.append((level_, loc, claim, fix, unit))
                if not parsed:
                    raise EngineError("veto 记录里没有任何可解析的 finding 行")
                for level_, loc, claim, fix, unit in parsed:
                    fid = finding_id_(doc, loc, claim, unit)
                    ledger.append(self.ledger_dir, "finding", finding_id=fid, doc=doc,
                                  unit=unit, level=level_, location=loc, claim=claim,
                                  fix=fix, basis=[], check="", by="author",
                                  path=self.unit_for(doc, unit).path,
                                  round_id="author-read")
                    deps = {k: b for k, b in self.blobmap(doc).items()
                            if k in (f"{unit}:{loc}", loc)}
                    ledger.append(self.ledger_dir, "verdict", doc=doc, unit=unit,
                                  role="author", location=loc, verdict="OPEN",
                                  finding_id=fid, deps=deps, round_id="author-read",
                                  quote="", cites=[])
                    added.append(fid)
            note_sha = hashlib.sha256(npath.read_bytes()).hexdigest() if npath and npath.is_file() else ""
            e = ledger.append(self.ledger_dir, "author-read", doc=doc, result=result,
                              mid=mid, note=str(npath) if npath else "", note_sha=note_sha,
                              head=gitio.head(self.root), findings=added)
            return {"seq": e["seq"], "result": result, "findings": added}
        raise EngineError(f"act 只能是 read / reclassify / resolve：{act}")

    def _defer_events(self, doc: str) -> dict[str, dict]:
        """未到期的作者 defer：{finding id: {until, consequence}}。到期后自动回到阻断项
        （defer 不改变 finding 状态）。"""
        today = datetime.date.today()
        out: dict[str, dict] = {}
        for e in self.events():
            if e["kind"] != "author-defer" or e.get("doc") != doc:
                continue
            until = str(e.get("defer_until", ""))
            try:
                if datetime.date.fromisoformat(until) < today:
                    continue
            except ValueError:
                continue
            out[e["finding_id"]] = {"until": until,
                                    "consequence": str(e.get("consequence", ""))}
        return out

    def _deferred_ids(self, doc: str) -> set[str]:
        return set(self._defer_events(doc))

    def unit_for_location(self, doc: str, location: str) -> str | None:
        """位置属于哪个单元：本单元的位置/条目，或上游单元被本单元引用的条目。"""
        for key in self.docs.get(doc, ()):
            u = self.unit_for(doc, key)
            text = _read(u.path, self.root)
            own = {p.id for p in split_positions(text, u)}
            if location in own:
                return key
            if u.kind == "scope" and location.startswith("scope#ML-"):
                return key
            if u.kind == "fact" and location.startswith("fact#F"):
                return key
        return None

    # -- gates --------------------------------------------------------------
    def _chapter_slice(self, unit: table.Unit, v: View) -> tuple[str, str]:
        """doc/seam 单元的章切片：(文本, sha)。切片带文档 H1 标题，供 doc 类工具解析。"""
        lines = v.lines
        heads: list[tuple[int, str]] = []
        for i, raw in enumerate(lines, 1):
            m = re.match(r"^##\s+(\d+)\.\s", raw)
            if m:
                heads.append((i, m.group(1)))
        want = {str(c).rstrip(".") for c in unit.chapters}
        picked = [(i, n) for i, n in heads if n in want]
        if not picked:
            return "", ""
        start = picked[0][0]
        after = [i for i, _ in heads if i > picked[-1][0]]
        end = (after[0] - 1) if after else len(lines)
        title = lines[0] if lines and lines[0].startswith("# ") and not lines[0].startswith("## ") else ""
        text = "\n".join(([title] if title else []) + lines[start - 1:end]).rstrip() + "\n"
        return text, hashlib.sha256(text.encode("utf-8")).hexdigest()

    def _read_paths(self, doc: str, unit: table.Unit, role: table.Role, v: View,
                    rdir: Path) -> list[tuple[str, str]]:
        """评审者的必读集：(说明, 路径)。doc/seam 单元与 doc 输入都读章切片，不读整篇。"""
        out: list[tuple[str, str]] = [(role.brief, "你的职责说明")]
        if unit.kind in ("doc", "seam") and unit.chapters:
            text, sha = self._chapter_slice(unit, v)
            ap = rdir / "artifact" / f"{unit.key}-{sha[:8]}.md"
            ap.parent.mkdir(parents=True, exist_ok=True)
            ap.write_text(text, encoding="utf-8")
            out.append((str(ap.relative_to(self.root)),
                        "被审对象（整篇切片，已包含全部章；上游各章不再另列）"
                        if unit.kind == "seam" else "被审对象（本章切片）"))
        else:
            out.append((unit.path, "被审对象"))
        for ik in unit.inputs:
            iu = self.unit_for(doc, ik)
            if iu.kind in ("doc", "seam") and iu.chapters:
                if (unit.kind == "seam" and iu.path == unit.path
                        and set(iu.chapters) <= set(unit.chapters)):
                    # seam 的被审对象是整篇切片：同一篇文档的各章切片是它的子集（同样的行，
                    # 只多一行 H1），不再重复列为必读。D01 实测：6 个角色各少读约 190KB。
                    # 依据集不受影响——verdict 的 deps 来自 plan 记录的位置 blob，不来自读回执。
                    continue
                iv = self.view(doc, ik)
                text, sha = self._chapter_slice(iu, iv)
                ip = rdir / "inputs" / f"{ik}-{sha[:8]}.md"
                ip.parent.mkdir(parents=True, exist_ok=True)
                ip.write_text(text, encoding="utf-8")
                out.append((str(ip.relative_to(self.root)), f"上游产物（{ik}）"))
            else:
                out.append((iu.path, f"上游产物（{ik}）"))
        for x in unit.extra_reads:
            out.append((x, "必读代码/材料"))
        # design 单元：design-review 必读本篇代码集（S1）的全部文件，读回执要求 100% 覆盖。
        # 它判的 CE-01..08 是「设计与代码是否对得上」，不读代码就只能是盖章（ruling-6 R3）。
        # 三个对抗角色不加：它们按 brief 用 grep 定位 + 读所需范围（README 的已知限制）。
        if unit.kind == "design" and role.name == "design-review":
            have = {p for p, _ in out}
            for q in self._code_set(doc, unit)[0]:
                if q not in have and (self.root / q).is_file():
                    out.append((q, "必读代码（本篇代码集）"))
        return out

    def _gate_binding(self, unit: table.Unit, v: View) -> tuple[dict, str]:
        """门的绑定：doc/seam 用章切片 blob，design 用设计文档 + os/ tree，其余用产物路径。"""
        binding: dict[str, str] = {}
        artifact = unit.path
        if unit.kind in ("doc", "seam") and unit.chapters:
            text, sha = self._chapter_slice(unit, v)
            binding[f"{unit.path}#{','.join(unit.chapters)}"] = sha
            artifact = ""
        else:
            binding[unit.path] = gitio.blob_id(v.head, unit.path, self.root) or ""
        if unit.kind == "design":
            binding["os@HEAD"] = gitio.tree_id("os", self.root)
            # 本篇代码集的三个输入都是门的被审对象：只改 CSV 不改设计文档时，旧门 PASS 也必须过期
            # （ruling-6 R4.2；_code_set_blobs 已把 @meta:doc_code_ref.csv 放进 verdict deps）。
            binding[CODE_REF_CSV] = (gitio.blob_id(v.head, CODE_REF_CSV, self.root) or "") \
                if (self.root / CODE_REF_CSV).is_file() else ""
            # 回归门跑什么由裁决文件决定：文件变了（增删包/脚本）门就过期
            from . import regress_gate
            for sf in regress_gate.scope_files(unit.path):
                binding[sf] = (gitio.blob_id(v.head, sf, self.root) or "") \
                    if (self.root / sf).is_file() else ""
        for ik in unit.inputs:
            iu = self.unit_for(v.doc, ik)
            if iu.kind in ("doc", "seam") and iu.chapters:
                iv = self.view(v.doc, ik)
                text, sha = self._chapter_slice(iu, iv)
                binding[f"{iu.path}#{','.join(iu.chapters)}"] = sha
            else:
                binding[iu.path] = gitio.blob_id(v.head, iu.path, self.root) or ""
        # 生产 root（仓库根）里把规则指纹绑进门；测试 fixture 的规则文件是临时件，
        # 绑进去会让同一测试内的两次 gates 因 fixture 变动而误判缺门。
        if self.root.resolve() == ROOT.resolve():
            binding["rules"] = self.rules_fingerprint()
        for g in unit.gates:
            if g.internal:
                binding[f"gate:{g.name}"] = "internal"
            elif len(g.argv) > 1:
                tool = self.root / g.argv[1]
                if tool.is_file():
                    binding[f"gate:{g.name}"] = hashlib.sha256(tool.read_bytes()).hexdigest()
        return binding, artifact

    @_stamps_converged
    def gates(self, doc: str, key: str) -> dict:
        unit = self.unit_for(doc, key)
        v = self.view(doc, key)
        if v.dirty:
            raise EngineError("工作区与 HEAD 不一致：先提交再跑门")
        binding, artifact = self._gate_binding(unit, v)
        results = {}
        # {codeset}：设计单元的机械门被审的是本篇代码集（S1 过滤版，ruling-6 R1.3/R4.1）。
        # 清单每次从当前 HEAD 工作区生成，落在 tmp/ 下，不进仓库、不跨轮复用；
        # 工具有 --freeze 的 sha 核对，所以清单与文件内容一一对应。
        codeset_path = ""
        if any("{codeset}" in a for g in unit.gates for a in g.argv):
            if unit.kind != "design":
                raise EngineError("{codeset} 只用于 design 单元（代码集来自本篇设计声明的落点）")
            files = self._ce_files(doc, unit)
            # 绝对路径：工具按自己的 ROOT 解析相对路径，夹具/别处调用会指错仓库
            manifest = {"files": [{"path": str(self.root / q),
                                   "sha256": hashlib.sha256(
                                       (self.root / q).read_bytes()).hexdigest()}
                                  for q in files]}
            cdir = self.run_dir.parent / "codeset"
            cdir.mkdir(parents=True, exist_ok=True)
            cf = cdir / f"{doc.replace('/', '__')}-{unit.key}-{v.head[:12]}.json"
            cf.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
            codeset_path = str(cf)
        for g in unit.gates:
            if g.internal:
                rc = INTERNAL_GATES[g.internal](v)
            else:
                use = artifact
                if not use:
                    text, sha = self._chapter_slice(unit, v)
                    sdir = self.run_dir.parent / "slices" / doc.replace("/", "__")
                    sdir.mkdir(parents=True, exist_ok=True)
                    use = str(sdir / f"{unit.key}-{sha[:8]}.md")
                    Path(use).write_text(text, encoding="utf-8")
                argv = [a.replace("{artifact}", use).replace("{root}", str(self.root))
                        .replace("{cargo_registry}", str(Path.home() / ".cargo" / "registry"))
                        # 章切片写在 tmp/ 下，但相对链接的解析基准是源文档所在目录
                        .replace("{docdir}", str((self.root / unit.path).parent))
                        .replace("{codeset}", codeset_path)
                        for a in g.argv]
                if g.docker:
                    # 容器离线、宿主 registry 只读挂载；宿主没有 registry 就没法离线跑，按失败
                    if not (Path.home() / ".cargo" / "registry").is_dir():
                        results[g.name] = 125
                        continue
                try:
                    r = subprocess.run(argv, cwd=self.root, capture_output=True, text=True,
                                       timeout=g.timeout)
                    rc = r.returncode
                except subprocess.TimeoutExpired:
                    # 超时是失败，不是异常：登记下来，门要保持「未过」而不是让 gates 崩掉
                    rc = 124
            results[g.name] = rc
            ledger.append(self.ledger_dir, "gate", doc=doc, unit=key, name=g.name, rc=rc,
                          head=v.head, binding=binding, form_only=g.form_only)
        return {"results": results, "ok": all(rc == 0 for rc in results.values())}

    def gates_current(self, doc: str, key: str) -> tuple[bool, list[str]]:
        unit = self.unit_for(doc, key)
        v = self.view(doc, key)
        binding, _ = self._gate_binding(unit, v)
        missing = []
        for g in unit.gates:
            ok = any(e["kind"] == "gate" and e.get("doc") == doc and e.get("unit") == key
                     and e.get("name") == g.name and e.get("rc") == 0
                     and e.get("binding") == binding for e in self.events())
            if not ok:
                missing.append(g.name)
        return (not missing), missing

    # -- verify -------------------------------------------------------------
    def verify(self, doc: str, key: str) -> dict:
        """重算一个单元的收敛状态。这是唯一的状态来源。"""
        unit = self.unit_for(doc, key)
        v = self.view(doc, key)
        evs = self.events()
        last_seq = evs[-1].get("seq", 0) if evs else 0
        ck = (doc, key, last_seq, self._view_key(doc, key, unit))
        if ck in self._verify_cache:
            return self._verify_cache[ck]
        bm = self.blobmap(doc)
        all_findings_pre = self._all_findings(doc, bm)
        deferred = self._deferred_ids(doc)
        own = {p.id for p in v.positions} | set(v.entries)
        commit_probe: dict[str, bool] = {}
        _own_cache: dict[str, set[str]] = {key: own}

        def _owns(unit_key: str, loc: str) -> bool:
            if unit_key not in _own_cache:
                try:
                    vv = self.view(doc, unit_key)
                    _own_cache[unit_key] = {p.id for p in vv.positions} | set(vv.entries)
                except Exception:
                    _own_cache[unit_key] = set()
            return loc in _own_cache[unit_key]

        relevant = []
        for f in all_findings_pre:
            loc = f["location"]
            if loc not in own:
                continue
            fu = f.get("unit", key)
            if fu == key or not _owns(fu, loc):
                relevant.append(f)
        # 「已处置」只有三条路：提出者在最后一次 OPEN 之后给过 RESOLVED / RETRACTED
        # （之后位置或上游又变、签名过期，只影响位置要不要重判，不算重新欠账）；作者亲签
        # defer / resolve；以及 P3 的位置自最后一次 OPEN 之后变过（作者 2026-12-03 裁决：
        # P3 当轮修掉即可，不必再开确认轮）。
        # 阻断级 finding 不再因为「位置变了」就算处置——旧实现里任意一次触及该位置的提交
        # （design 单元里甚至是任意一次触及 os/ 的提交）都能把 P1 从阻断清单里抹掉，
        # 修复之后提出者还没复审，单元就可以报「open_blocking=0」。
        fixed_p3 = {f["id"] for f in all_findings_pre
                    if f["location"] in own and f["level"] == "P3" and f["state"] == "open"
                    and f["id"] not in deferred
                    and self._finding_location_changed(doc, f, bm, commit_probe)}
        closed = self._closed_findings(doc)
        handled = {f["id"] for f in all_findings_pre
                   if f["location"] in own
                   and (f["state"] != "open" or f["id"] in deferred
                        or f["id"] in closed)} | fixed_p3
        dispatched = {e.get("role") for e in evs
                      if e["kind"] == "dispatch" and e.get("doc") == doc
                      and e.get("unit") == key and not e.get("void")}
        missing_roles = [r.name for r in unit.roles if r.name not in dispatched]
        # 最后真实轮（有非 void 派发）：它的 plan 记录了本轮各位置的 blob。
        last_round = None
        for e in reversed(evs):
            if (e["kind"] == "round" and e.get("doc") == doc
                    and e.get("unit") == key
                    and any(d["kind"] == "dispatch" and not d.get("void")
                            and d.get("round_id") == e["round_id"] for d in evs)):
                last_round = e
                break
        round_bm = self._round_blobmap(key, v, last_round)
        # 对回该轮 blob 的豁免**只给「最后真实轮报出的 P3、其后被修过」的位置**（作者 2026-12-03：
        # 这批 P3 的修复提交不必再开确认轮）。其余位置在最后真实轮之后有任何改动都要重判。
        # 旧实现对最后真实轮的全部 verdict 一律豁免：收敛之后把整段改掉、只重跑机械门，
        # 就能重新「converged」——未审内容就这样洗白（夹具上已复现）。
        last_rid = last_round["round_id"] if last_round else None
        p3_fixed_last = {f["location"] for f in relevant if f["id"] in fixed_p3
                         and self._last_open_round(doc, f["id"]) == last_rid}
        fid_level = {f["id"]: f["level"] for f in all_findings_pre}
        p3_open = self._p3_open_seq(evs, fid_level)
        # 作者亲签的 defer 是唯一能把 P2 移出阻断的通道（记 defer-until / defer-consequence，
        # 到期自动回到阻断）；P3 本来就不阻断。
        open_blocking = [f for f in relevant if f["state"] == "open"
                         and f["level"] in BLOCKING and f["id"] not in deferred
                         and f["id"] not in handled]
        backlog = [f for f in relevant if f["state"] == "open"
                   and (f["level"] not in BLOCKING or f["id"] in deferred)]
        # P3 必须当轮修掉，但修掉后不必再开一圈确认；已修 P3 因后续提交导致 verdict 过期，
        # 不算欠账。open_p3 只保留「位置自最后一次 OPEN 以来没变过」的项。
        open_p3_all = [f for f in relevant if f["state"] == "open"
                       and f["level"] == "P3" and f["id"] not in deferred]
        open_p3 = [f for f in open_p3_all if f["id"] not in handled]
        # 收尾（作者 2026-12-05 修订案）：连续 ≥N 轮「只有 P3 或没有发现」，评审到此为止——
        # 这段洁净轮里给过、且在最后一个洁净轮开轮时仍然有效的 verdict 算数，此后对产物的
        # 修改（修 P3 及必要联动）不再要求重判（主对话自查提交，门过即收敛）。
        # 更早的 verdict 仍要求位置没变；上游条目这些产物之外的依据任何时候都要当前。
        # 以最近一次收敛标记为界：收敛之后再改的内容不算收尾修复，要重新经过两轮。
        # 还没有标记的单元（旧规则下收敛的）只认现行规则下开的洁净轮：旧轮不知道这条豁免，
        # 它之后改过的产物都是当时要求评审过的——拿旧轮当边界，等于把落地之后的未审改动
        # 放行成收尾修复。
        need_ = getattr(unit, "clean_rounds_required", 2)
        rounds = [e for e in evs if e["kind"] == "round" and e.get("doc") == doc
                  and e.get("unit") == key]
        frozen = next((e for e in reversed(evs) if e["kind"] == "converged"
                       and e.get("doc") == doc and e.get("unit") == key), None)
        live = rounds
        if frozen:
            touched = self._product_commits_since(unit, frozen.get("head") or "")
            if touched is None or touched:    # 标记处的提交不在当前历史里：拿不准就按「改过」算
                live = [r for r in rounds if r.get("seq", 0) > frozen.get("seq", 0)]
        run = self._clean_run(live, fid_level, self._deferred_ids(doc))      # 由近到远
        in_run: set[str] = set()
        bm_tail: dict[str, str] | None = None
        if len(run) >= need_ and not open_blocking and not unit.strict_revalidate:
            # 豁免只给「最后一个洁净轮开轮时仍然有效」的 verdict：那之后才变的产物，才是收尾
            # 修复改的。更早就不有效的（洁净轮之前改过、评审者又漏判了它）照常要重判。
            # plan 读不到就不豁免。
            bm_tail = self._plan_time_blobs(run[0])
            if bm_tail is not None and (frozen or self._planned_under_current_rules(run[0])):
                in_run = {r["round_id"] for r in run}
        coverage: dict[str, dict[str, bool]] = {}
        for role in unit.roles:
            cov: dict[str, bool] = {}
            for p in v.required():
                latest_ok = None
                blocking_open = False
                for e in evs:
                    if not (e["kind"] == "verdict" and e.get("doc") == doc
                            and e.get("unit") == key and e.get("role") == role.name
                            and e.get("location") == p.id
                            and not e.get("void")):
                        continue
                    extra = (round_bm if (last_round and p.id in p3_fixed_last
                                          and e.get("round_id") == last_round["round_id"])
                             else None)
                    deps = e.get("deps") or {}
                    if not self._verdict_deps_current(doc, key, deps, bm, extra):
                        if (e.get("round_id") not in in_run
                                or not self._deps_current(deps, bm_tail)   # 最后一个洁净轮开轮时有效
                                or not self._deps_current_outside(doc, key, deps, bm)):
                            continue
                    if e["verdict"] in ("OK", "RESOLVED") or e["seq"] in p3_open:
                        # 只挂着记录级 P3 的 OPEN 与 OK 同义：位置照常通过，P3 仍要当轮修掉
                        latest_ok = e
                        blocking_open = False
                    elif e["verdict"] == "OPEN":
                        fid = e.get("finding_id")
                        if fid and (fid_level.get(fid) not in BLOCKING or fid in handled):
                            # P3 backlog OPEN 不剥夺位置覆盖
                            pass
                        else:
                            blocking_open = True
                            latest_ok = None
                cov[p.id] = bool(latest_ok) and not blocking_open
            coverage[role.name] = cov
        all_findings = all_findings_pre
        own_locs = own
        # B8 刹车：同一 finding 连续 3 个不同依据集的 OPEN 且其间无 RESOLVED → 争议；
        # 同一（角色，位置）累计第 4 条不同阻断级 finding → 高频位置（进终审包，不直接阻断）。
        #
        # 2026-12-04 修正：旧判据只数「不同依据集」的 OPEN，于是「内容一个字没变、同一个
        # finding 被每轮重报」这种最该拦的空转恰好不触发（deps 每次相同 → distinct=1）。
        # 现在改为数 OPEN 次数本身：同一 finding 自上次结清以来被 OPEN ≥3 次就是争议，
        # 不管依据集是否相同。内容变了又变、每次都判 OPEN 的，同样落进这条。
        contested = []
        for f in relevant:
            if f["state"] != "open" or f["level"] not in BLOCKING or f["id"] in deferred:
                continue      # P3 是记录级 backlog：反复 OPEN 不构成争议，也不阻断收敛。
                #              作者已签 defer 的 finding 同理：提示词要求评审者每轮对它写一行 OPEN
            closes = [e["seq"] for e in evs
                      if e.get("finding_id") == f["id"]
                      and (e["kind"] == "author-resolve"
                           or (e["kind"] == "verdict"
                               and e.get("verdict") in ("RESOLVED", "RETRACTED")))]
            last_close = max(closes, default=0)
            opens = [e for e in evs
                     if e["kind"] == "verdict" and e.get("finding_id") == f["id"]
                     and e.get("verdict") == "OPEN" and e["seq"] > last_close]
            # 按不同 dispatch 计数：同一份报告里既写 finding 行又写 OPEN 行会带同一个
            # dispatch seq，按事件数算会在第二次就误触争议（2026-12-04 模拟器 S7/S8 实测）。
            open_dispatches = {e.get("dispatch") or e["seq"] for e in opens}
            if len(open_dispatches) < 3:
                continue
            # 主对话在最后一次 OPEN 之后新登记了反驳，且此前没有哪次反驳已被这份 OPEN 回绝：
            # 先让评审者回应一轮（README：ADJUDICATE → plan 重判）。旧实现一到这里就只给 author，
            # 与那句文案对不上；Batch J 之后撤回必须先有 ADJUDICATE，这个出口在争议状态下更得是通的。
            # 回应仍是 OPEN 的话，_decision_before_last_open 就是 ADJUDICATE，next 的
            # 「反驳已交给提出者、内容没变却仍判 OPEN」那条会交作者，不会再转一轮。
            if ((self._last_decision(doc, key, f["id"]) or {}).get("disposition") == "ADJUDICATE"
                    and (self._decision_before_last_open(doc, key, f["id"]) or {}
                         ).get("disposition") != "ADJUDICATE"):
                continue
            contested.append({"id": f["id"], "location": f["location"],
                              "opens": len(open_dispatches)})
        groups: dict[tuple, set] = {}
        skel = {e["seq"] for e in evs if e["kind"] == "dispatch" and is_skeleton_dispatch(e)}
        for e in evs:
            if (e["kind"] == "finding" and e.get("doc") == doc
                    and e.get("dispatch") not in skel          # 骨架留下的占位行不算
                    and e.get("level") in BLOCKING and e.get("location") in own_locs):
                groups.setdefault((e.get("by"), e.get("location")), set()).add(e["finding_id"])
        high_frequency = [{"by": by, "location": loc, "findings": len(ids)}
                          for (by, loc), ids in groups.items() if len(ids) >= 4]
        # 洁净轮计数器（作者 2026-12-01/12-04 裁决）：遇到 P0/P1/P2 清零，只有 P3 或无发现加一。
        clean_rounds = self._clean_rounds(doc, key, fid_level)
        gates_ok, gates_missing = self.gates_current(doc, key)
        upstream = {ik: self.verify(doc, ik)["converged"] if ik in self.docs[doc] else False
                    for ik in unit.inputs}
        clean = not v.dirty
        need_clean = getattr(unit, "clean_rounds_required", 2)
        # 「最后一个洁净轮必须是全量轮」（me-agent 2026-12-03 F2）已由作者 2026-12-05 修订案取代：
        # 全量轮每轮只报 P3、每修一次就有位置过期，这一条永远凑不上（D01 body-ch12 r05–r17、
        # outline-ch12 43 轮实测）。全量通读改由 plan 保证：有一轮洁净之后再判就是全量轮。
        last_clean_full = self._last_clean_round_full(doc, key, fid_level)
        converged = (all(all(c.values()) for c in coverage.values()) and not open_blocking
                     and not open_p3
                     and not contested and not missing_roles and gates_ok
                     and all(upstream.values()) and clean
                     and clean_rounds >= need_clean)
        tail_info = None
        if in_run:
            # 收尾提交：最后一个洁净轮之后触及产物、未经评审的提交（主对话自查；作者核对用）
            tail_info = {"rounds": [r["round_id"] for r in reversed(run)],
                         "commits": [f"{c['hash'][:7]} {c.get('subject', '')[:48]}"
                                     for c in (self._product_commits_since(
                                         unit, run[0].get("head") or "") or [])]}
        state = {
            "doc": doc, "unit": key, "converged": converged,
            "last_clean_round_full": last_clean_full, "tail": tail_info,
            "coverage": coverage,
            "uncovered": {r: [p for p, ok in c.items() if not ok] for r, c in coverage.items()},
            "open_blocking": open_blocking, "open_p3": open_p3,
            "open_p3_all": open_p3_all,
            "open_findings": relevant,
            "backlog": backlog, "gates_ok": gates_ok, "gates_missing": gates_missing,
            "missing_dispatches": missing_roles, "contested": contested,
            "high_frequency": high_frequency,
            "clean_rounds": clean_rounds, "clean_rounds_required": need_clean,
            "upstream": upstream, "clean": clean, "head": v.head,
            "ledger": self.ledger_anchor(), "draft": self.draft,
        }
        self._verify_cache[ck] = state
        return state

    def _closed_findings(self, doc: str) -> set[str]:
        """最后一次 OPEN 之后，提出者（或作者）给过非 void 的 RESOLVED / RETRACTED /
        author-resolve 的 finding。

        这条 RESOLVED 后来可能因为位置或上游又变了而过期（B1：依据集变了 verdict 就过期）。
        过期只影响位置的覆盖——位置要重判、提出者会在下一轮的未决清单里再看到它——
        不等于这条 finding 又成了欠账：提出者已经复审过一次。
        反过来，从来没被提出者结掉的阻断级 finding，不能因为「位置变了」就算处置。
        """
        by: dict[str, str] = {}
        loc: dict[str, str] = {}
        confirmers: dict[str, set[str]] = {}      # 作者的 finding 由本单元角色确认（与 _all_findings 一致）
        out: set[str] = set()
        for e in self.events():
            k = e["kind"]
            if k == "finding" and e.get("doc") == doc:
                fid = e["finding_id"]
                by[fid] = e.get("by")
                loc[fid] = e.get("location")
                if e.get("by") == "author" and e.get("unit"):
                    confirmers[fid] = {r.name for r in self.unit_for(doc, e["unit"]).roles}
            elif k == "author-resolve" and e.get("doc") == doc:
                if e.get("finding_id") in by:
                    out.add(e["finding_id"])
            elif (k == "verdict" and e.get("doc") == doc and e.get("finding_id") in by
                  and not e.get("void")
                  and e.get("role") in (by[e["finding_id"]], "author", *confirmers.get(e["finding_id"], ()))
                  and e.get("location") == loc.get(e["finding_id"])):
                if e["verdict"] == "OPEN":
                    out.discard(e["finding_id"])
                elif e["verdict"] in ("RESOLVED", "RETRACTED"):
                    out.add(e["finding_id"])
        return out

    def _last_open_round(self, doc: str, fid: str) -> str | None:
        last = None
        for e in self.events():
            if (e["kind"] == "verdict" and e.get("doc") == doc
                    and e.get("finding_id") == fid and e.get("verdict") == "OPEN"):
                last = e.get("round_id")
        return last

    @staticmethod
    def _round_clean_state(evs: list[dict], r: dict, levels: dict[str, str],
                           deferred: frozenset[str] | set[str] = frozenset()) -> str:
        """一轮对洁净计数器的贡献：'skip'（未派发，跳过）/ 'clean'（+1）/ 'dirty'（清零）。

        洁净 = 本轮所有计划角色都已给出非 void 报告，且本轮既无阻断级 finding 也无阻断级 OPEN。
        级别按当前值（含作者 reclassify）；全 void 或只完成部分角色的残轮不得 +1。
        作者已签 defer 的 finding 除外：提示词要求评审者「对它写一行 OPEN 即可、位置照常判」，
        这行 OPEN 若把轮判脏，洁净计数永远是 0，`next` 会无限要求再判一轮，且没有任何刹车
        （2026-12-04 第四辑自查实验：照提示写的评审者 5 轮全是 0，不写那一行则 2 轮收敛）。
        """
        rid = r["round_id"]
        dispatches = [e for e in evs if e["kind"] == "dispatch" and e.get("round_id") == rid]
        if not dispatches:
            return "skip"
        got = {e.get("role") for e in dispatches if not e.get("void")}
        planned = set(r.get("roles") or ())
        if not got or (planned and not planned <= got):
            return "dirty"
        if any(e["kind"] == "finding" and e.get("round_id") == rid
               and levels.get(e.get("finding_id")) in BLOCKING for e in evs):
            return "dirty"
        if any(e["kind"] == "verdict" and e.get("round_id") == rid and not e.get("void")
               and e.get("verdict") == "OPEN"
               and levels.get(e.get("finding_id")) in BLOCKING
               and e.get("finding_id") not in deferred for e in evs):
            return "dirty"
        return "clean"

    def _last_clean_round(self, doc: str, key: str, levels: dict[str, str] | None = None) -> dict | None:
        """最近一个洁净轮：从最后一轮往前，跳过没有派发的轮；遇到不洁净的轮即停。没有则 None。"""
        evs = self.events()
        rounds = [e for e in evs if e["kind"] == "round" and e.get("doc") == doc
                  and e.get("unit") == key]
        if levels is None:
            levels = {f["id"]: f["level"] for f in self._all_findings(doc, self.blobmap(doc))}
        for r in reversed(rounds):
            st = self._round_clean_state(evs, r, levels, self._deferred_ids(doc))
            if st == "skip":
                continue
            return r if st == "clean" else None
        return None

    def _last_clean_round_full(self, doc: str, key: str, levels: dict[str, str] | None = None) -> bool:
        """最近一个洁净轮是不是全量轮——只留作显示，不再参与 converged（作者 2026-12-05 修订案）。

        全量 = 该轮每个本单元角色的 plan 位置覆盖全部必判位置，且该角色在该轮对全部必判
        位置都有非 void 的 OK/RESOLVED（只挂着 P3 的 OPEN 与 OK 同义，见 `_p3_open_seq`）。
        它曾是收敛条件（me-agent 2026-12-03 判决 F2）：全量轮每轮只报 P3、每修一次就有位置
        过期，这一条永远凑不上。全量通读现在由 plan 保证（有一轮洁净之后再判就是全量轮）。"""
        r = self._last_clean_round(doc, key, levels)
        if r is None:
            return False
        pp = self.root / (r.get("plan_path") or "")
        if not pp.is_file():
            return False
        try:
            plan = json.loads(pp.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return False
        required = {p.id for p in self.view(doc, key).required()}
        if not required:
            return True
        evs = self.events()
        p3o = self._p3_open_seq(evs, levels if levels is not None else self._finding_levels(doc))
        rid = r["round_id"]
        for role in self.unit_for(doc, key).roles:
            pr = (plan.get("prompts") or {}).get(role.name) or {}
            if not required <= set(pr.get("positions") or []):
                return False
            got = {e.get("location") for e in evs
                   if e["kind"] == "verdict" and e.get("round_id") == rid
                   and e.get("role") == role.name and not e.get("void")
                   and (e.get("verdict") in ("OK", "RESOLVED") or e["seq"] in p3o)}
            if not required <= got:
                return False
        return True

    def _finding_levels(self, doc: str) -> dict[str, str]:
        return {f["id"]: f["level"] for f in self._all_findings(doc, self.blobmap(doc))}

    @staticmethod
    def _p3_open_seq(evs: list[dict], levels: dict[str, str]) -> set[int]:
        """只挂着记录级 P3 的 OPEN verdict 事件的 seq——覆盖与全量轮判定里它们与 OK 同义。

        P3 是记录级：位置只有 P3 时照常通过，评审者写 OK 还是 OPEN 只是行文差别。
        以前 OPEN 一律不算通过：评审者写了 OPEN，P3 当轮修掉（位置文本变了）之后，引擎为了
        补一个 OK 再开一轮；这一轮是覆盖规则逼出来的，不在洁净轮计数之内，每轮再冒一条新 P3
        就再逼一轮（2026-12-04 p3_stream 实验：换着位置报新 P3 → 死循环），与「P3 修完不需要
        再开确认轮」（作者 2026-12-03 裁决）相悖。
        写了 finding id 的看它的级别；没写的看同一份报告（同一 dispatch）在该位置报出的 finding
        是否全是 P3。该位置一条 finding 都没有的「空 OPEN」仍然不算通过。
        """
        reported: dict[tuple, list[str]] = {}
        for e in evs:
            if e["kind"] == "finding":
                reported.setdefault((e.get("dispatch"), e.get("location")), []).append(e["finding_id"])
        out: set[int] = set()
        for e in evs:
            if e["kind"] != "verdict" or e.get("void") or e.get("verdict") != "OPEN":
                continue
            fid = e.get("finding_id")
            if fid:
                if levels.get(fid) == "P3":
                    out.add(e["seq"])
            else:
                ids = reported.get((e.get("dispatch"), e.get("location"))) or []
                if ids and all(levels.get(x) == "P3" for x in ids):
                    out.add(e["seq"])
        return out

    def _clean_rounds(self, doc: str, key: str, levels: dict[str, str] | None = None) -> int:
        """洁净轮计数器：从最后一轮往前数，连续「全角色有效、无阻断级 finding/OPEN」的轮数。

        作者 2026-12-01/12-04 裁决：就是一个计数器——遇到 P0/P1/P2 清零，只有 P3 或
        无发现则加一，≥2 才收敛（「最后一轮须是全量轮」已由作者 2026-12-05 修订案取消）。
        没有派发的轮跳过，不打断也不计数。
        """
        evs = self.events()
        rounds = [e for e in evs if e["kind"] == "round" and e.get("doc") == doc
                  and e.get("unit") == key]
        if levels is None:
            levels = {f["id"]: f["level"] for f in self._all_findings(doc, self.blobmap(doc))}
        n = 0
        for r in reversed(rounds):
            st = self._round_clean_state(evs, r, levels, self._deferred_ids(doc))
            if st == "skip":
                continue
            if st != "clean":
                break
            n += 1
        return n

    # -- 收尾（作者 2026-12-05 修订案）------------------------------------------
    def _clean_run(self, rounds: list[dict], levels: dict[str, str],
                   deferred: frozenset[str] | set[str]) -> list[dict]:
        """从 rounds 末尾往前数的连续洁净轮（由近到远）。遇到不洁净的轮即停，没有派发的轮跳过。"""
        evs = self.events()
        out: list[dict] = []
        for r in reversed(rounds):
            st = self._round_clean_state(evs, r, levels, deferred)
            if st == "skip":
                continue
            if st != "clean":
                break
            out.append(r)
        return out

    def _stamp_converged(self, doc: str, key: str) -> None:
        """单元此刻已收敛：在账本里记一笔（同一 head 不重复记）。

        收尾豁免以它为界——其后又有产物提交，就是收敛之后的改动，不是收尾修复（夹具 12.1）。
        记在写操作收尾处（`_stamps_converged`）：收敛发生在哪一步就记在哪一步，不用回头猜。
        """
        try:
            st = self.verify(doc, key)
            if not st["converged"]:
                return
            prev = next((e for e in reversed(self.events()) if e["kind"] == "converged"
                         and e.get("doc") == doc and e.get("unit") == key), None)
            if prev:
                touched = self._product_commits_since(self.unit_for(doc, key),
                                                       prev.get("head") or "")
                if touched is not None and not touched:
                    return      # 上次标记之后产物没动过：还是那一次收敛，不重复记
            ledger.append(self.ledger_dir, "converged", doc=doc, unit=key, head=st["head"])
        except Exception:       # noqa: BLE001  标记只是留痕，不能让写操作失败
            return

    def _product_commits_since(self, unit, since: str) -> list[dict] | None:
        """since 之后触及本单元产物的提交（design 单元含 os/）；since 不在当前历史里返回 None。"""
        try:
            return gitio.commits_touching(self._product_paths(unit), since, self.root)
        except gitio.GitError:
            return None

    @staticmethod
    def _product_paths(unit) -> list[str]:
        return [unit.path] + (["os"] if unit.kind == "design" else [])

    def _deps_current_outside(self, doc: str, key: str, deps: dict[str, str],
                              bm: dict[str, str]) -> bool:
        """收尾豁免的第二道：verdict 依据里不属于本单元产物的键（上游条目）是否仍然当前。

        本单元自己的产物——位置（`<unit>:…`）、自己的条目、design 单元的代码集——可以不新鲜，
        那是收尾修复改的；其余键（上游单元的条目）必须当前：上游变了就不是「只修 P3」。
        design 单元沿用 fail-closed：依据里必须带本篇代码集的键。
        """
        unit = self.unit_for(doc, key)
        if unit.kind == "design" and not all(k in deps for k in self._code_dep_keys(doc, key)):
            return False
        v = self.view(doc, key)
        pref = f"{key}:"
        own = set(self._code_dep_keys(doc, key)) if unit.kind == "design" else set()
        return all(bm.get(k) == b for k, b in deps.items()
                   if not (k.startswith(pref) or k in v.entries or k in own))

    # -- progress -----------------------------------------------------------
    def _round_stats(self, doc: str, key: str) -> list[dict]:
        """每一轮的「有效工作」：新 finding 数、触及本单元产物的产品提交、净行数。

        「空转」不靠感觉：一轮既没有新 finding、也没有触及本单元产物的提交，
        就是空转轮；连续三轮即标 stagnation，`progress` 与 `next` 都会显示。
        """
        evs = self.events()
        unit = self.unit_for(doc, key)
        rounds = [e for e in evs if e["kind"] == "round" and e.get("doc") == doc
                  and e.get("unit") == key]
        out: list[dict] = []
        for i, r in enumerate(rounds):
            nxt = rounds[i + 1] if i + 1 < len(rounds) else None
            fid_here = {e["finding_id"] for e in evs
                        if e["kind"] == "finding" and e.get("doc") == doc
                        and e.get("unit") == key and e.get("round_id") == r["round_id"]}
            lo, hi = r["at"], (nxt["at"] if nxt else None)
            commits = gitio.commits_touching_since(lo, [unit.path], self.root, until=hi)
            out.append({"round": r["round_id"], "cause": r.get("cause"),
                        "findings": len(fid_here), "commits": len(commits)})
        return out

    def audit(self, doc: str) -> dict:
        """产品/元工作的体量与空转统计。只读。"""
        units = {}
        product_commits = 0
        stagnation = []
        no_report_stagnation = []
        evs_all = self.events()
        for key in self.docs.get(doc, ()):
            stats = self._round_stats(doc, key)
            product_commits += sum(s["commits"] for s in stats)
            run = 0
            worst = 0
            for s in stats:
                if s["findings"] == 0 and s["commits"] == 0:
                    run += 1
                    worst = max(worst, run)
                else:
                    run = 0
            if worst >= 3:
                stagnation.append({"unit": key, "consecutive_empty_rounds": worst})
            # 「派发后无有效报告」与「全 void」分开计数：前者是供应商/轮询 stall 的指纹，
            # 后者是合同/工具问题（代理确实工作了，报告没通过）。最后一轮可能在飞，
            # 没有 dispatch 事件时不计；它一旦被下一轮取代就会进入历史计数。
            rounds = [e for e in evs_all if e["kind"] == "round"
                      and e.get("doc") == doc and e.get("unit") == key]
            no_report = 0
            void_only = 0
            nr_run = 0
            nr_worst = 0
            for i, r in enumerate(rounds):
                ds = [e for e in evs_all if e["kind"] == "dispatch"
                      and e.get("round_id") == r["round_id"]]
                if ds:
                    nr_run = 0
                    if not any(not e.get("void") for e in ds):
                        void_only += 1
                    continue
                if i == len(rounds) - 1:
                    continue
                no_report += 1
                nr_run += 1
                nr_worst = max(nr_worst, nr_run)
            if nr_worst >= 2:
                no_report_stagnation.append({"unit": key,
                                             "consecutive_no_report_rounds": nr_worst})
            units[key] = {"rounds": len(stats), "empty_rounds":
                          sum(1 for s in stats if s["findings"] == 0 and s["commits"] == 0),
                          "max_consecutive_empty": worst,
                          "no_report_rounds": no_report,
                          "void_only_rounds": void_only}
        paths = [u.path for u in (self.unit_for(doc, k) for k in self.docs[doc])]
        vs = gitio.numstat("3295f3733", paths, self.root)
        # 微提交：一次产品提交只改 1–2 行、且 message 带「复核/新增行/补…引文」。
        # 这是判据逼出来的假工作的指纹（第一晚 9 个 fact 提交里 6 个是 1/1 行）。
        micro = []
        paths_all = [u.path for u in (self.unit_for(doc, k) for k in self.docs[doc])]
        r = gitio.commits_touching(paths_all, "3295f3733", self.root)
        for c in r:
            add, dele = _single_commit_numstat(c["hash"], paths_all, self.root)
            if add + dele <= 2 and re.search(r"复核|新增行|引文", c["subject"]):
                micro.append({"hash": c["hash"], "subject": c["subject"],
                              "add": add, "del": dele})
        return {"doc": doc, "units": units, "stagnation": stagnation,
                "no_report_stagnation": no_report_stagnation,
                "product_commits": product_commits, "product_lines": vs,
                "micro_commits": micro, "micro_commit_count": len(micro)}

    def progress(self, doc: str) -> dict:
        evs = self.events()
        rounds = [e for e in evs if e["kind"] == "round" and e.get("doc") == doc]
        units = {}
        for key in self.docs[doc]:
            st = self.verify(doc, key)
            unit = self.unit_for(doc, key)
            mine = [e for e in rounds if e["unit"] == key]
            since = None
            if mine:
                since = self._commit_before(mine[0]["at_ms"])
            paths = [unit.path]
            commits = gitio.commits_touching(paths, since, self.root) if since else []
            add, dele = gitio.numstat(since, paths, self.root) if since else (0, 0)
            units[key] = {
                "state": "converged" if st["converged"] else (
                    "待修" if st["open_blocking"] else ("未覆盖" if any(
                        st["uncovered"].values()) else "门未过或上游未收敛")),
                "rounds": len(mine),
                "dispatches": sum(1 for e in evs if e["kind"] == "dispatch"
                                  and e.get("doc") == doc and e.get("unit") == key),
                "void": sum(1 for e in evs if e["kind"] == "dispatch" and e.get("doc") == doc
                            and e.get("unit") == key and e.get("void")),
                "commits": len(commits), "add": add, "del": dele,
                "open_blocking": len(st["open_blocking"]), "backlog": len(st["backlog"]),
                "uncovered": sum(len(x) for x in st["uncovered"].values()),
                "gates_missing": st["gates_missing"],
                "retracted": sum(1 for f in st["open_findings"] if f["state"] == "retracted"),
                "escalated": sum(1 for e in evs if e["kind"] == "decide"
                                 and e.get("doc") == doc and e.get("unit") == key
                                 for d in e["decisions"] if d["disposition"] == "ESCALATE"),
                "contested": len(st.get("contested", [])),
                "high_frequency": len(st.get("high_frequency", [])),
                "tail": (st.get("tail") or {}).get("commits", []),
            }
        return {"doc": doc, "units": units, "rounds": len(rounds)}

    def _commit_before(self, at_ms: int) -> str | None:
        import datetime as _dt
        t = _dt.datetime.fromtimestamp(at_ms / 1000, _dt.timezone.utc)
        r = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.root, capture_output=True, text=True)
        head = r.stdout.strip()
        r = subprocess.run(["git", "log", "-1", "--before", t.isoformat(), "--format=%H"],
                           cwd=self.root, capture_output=True, text=True)
        return r.stdout.strip() or head


def _single_commit_numstat(commit: str, paths: list[str], root: Path) -> tuple[int, int]:
    out = gitio._git("show", "--numstat", "--format=", commit, "--", *paths, root=root)
    add = dele = 0
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
            add += int(parts[0])
            dele += int(parts[1])
    return add, dele


def _shell_words(cmd: str) -> list[tuple[str, int, int]]:
    """把 shell 命令粗切成词：(去掉引号的词文本, 起, 止)。

    认单引号、双引号与反斜杠转义；引号里的 | ; & 不算分隔符。操作符
    （|、||、;、&&、换行、括号）各算一个词，用来认出下一条简单命令从哪里开始。
    """
    words: list[tuple[str, int, int]] = []
    i, n = 0, len(cmd)
    while i < n:
        ch = cmd[i]
        if ch in " \t\r":
            i += 1
            continue
        if ch in "|;&()<>\n":
            j = i + 1
            while j < n and cmd[j] == ch and ch not in ";\n":
                j += 1
            words.append((cmd[i:j], i, j))
            i = j
            continue
        start, buf = i, []
        while i < n and cmd[i] not in " \t\r|;&()<>\n":
            if cmd[i] == "'":
                j = cmd.find("'", i + 1)
                if j < 0:
                    buf.append(cmd[i + 1:]); i = n
                else:
                    buf.append(cmd[i + 1:j]); i = j + 1
            elif cmd[i] == '"':
                j = i + 1
                while j < n and cmd[j] != '"':
                    j += 2 if cmd[j] == "\\" else 1
                buf.append(cmd[i + 1:j]); i = min(j + 1, n)
            elif cmd[i] == "\\":
                buf.append(cmd[i + 1:i + 2]); i += 2
            else:
                buf.append(cmd[i]); i += 1
        words.append(("".join(buf), start, i))
    return words


def _is_op(word: str) -> bool:
    return bool(word) and all(ch in "|;&()<>\n" for ch in word)


_GREP_FAMILY = ("grep", "egrep", "fgrep", "zgrep", "rg", "ack", "ag", "ack-grep")
_WRAPPERS = ("sudo", "nohup", "env", "time", "command", "xargs", "nice", "exec")


def _exclusion_spans(cmd: str) -> list[tuple[int, int]]:
    """命令里「排除模式」参数在命令串里的区间：这些位置上出现 reports/、账本路径是在把它们
    排除掉，不是在读。

    只认 grep/rg 一族的 -v（--invert-match）、--exclude…、--glob '!…' 后面跟的那个模式，
    以及 find 里被 -not / ! 修饰或后面接 -prune 的 -path / -name 模式。模式**之外**的位置
    不算排除：`grep -v x /reports/r9.md` 被读的是报告。含命令替换或重定向的模式参数也不算
    （`grep -v "$(cat …/reports/r9.md)"` 是借排除之名去读）。
    """
    spans: list[tuple[int, int]] = []

    def take(s: int, e: int) -> None:
        if not any(x in cmd[s:e] for x in ("$(", "`", "<", ">")):
            spans.append((s, e))

    words = _shell_words(cmd)
    k, n = 0, len(words)
    while k < n:
        while k < n and re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", words[k][0]):
            k += 1                                   # 环境变量赋值
        if k >= n or _is_op(words[k][0]):
            k += 1
            continue
        name = words[k][0].rsplit("/", 1)[-1]
        k += 1
        while name in _WRAPPERS and k < n and not _is_op(words[k][0]):
            name = words[k][0].rsplit("/", 1)[-1]
            k += 1
        args = []
        while k < n:
            w = words[k][0]
            if w and w[0] in "<>":
                # 重定向：丢掉前面的数字（`2>/dev/null` 的 2）与后面的目标（含 heredoc 的
                # 定界符），否则它们会被当成 grep 的模式或文件参数；命令本身还没完。
                if args and args[-1][0].isdigit():
                    args.pop()
                k += 1
                if k < n and not _is_op(words[k][0]):
                    k += 1
                continue
            if _is_op(w):
                break
            args.append(words[k])
            k += 1
        for a, s, e in args:
            if a.startswith((":!", ":(exclude")):      # git pathspec 排除
                take(s, e)
        if name in _GREP_FAMILY:
            invert = pattern_seen = after_ddash = False
            j = 0
            while j < len(args):
                a, s, e = args[j]
                if after_ddash or a == "-":
                    pass
                elif a == "--":
                    after_ddash = True
                elif a.startswith("--"):
                    opt = a.split("=", 1)[0]
                    if opt == "--invert-match":
                        invert = True
                    elif opt in ("--exclude", "--exclude-dir"):
                        if "=" in a:
                            take(s + len(opt) + 1, e)
                        elif j + 1 < len(args):
                            take(*args[j + 1][1:]); j += 1
                    elif opt in ("--glob", "--regexp"):
                        if j + 1 < len(args):
                            nxt, ns, ne = args[j + 1]
                            if (opt == "--glob" and nxt.startswith("!")) or (opt == "--regexp" and invert):
                                take(ns, ne)
                            j += 1
                elif a.startswith("-"):
                    if "v" in a[1:]:
                        invert = True
                    if a in ("-e", "-g") and j + 1 < len(args):
                        nxt, ns, ne = args[j + 1]
                        if (a == "-g" and nxt.startswith("!")) or (a == "-e" and invert):
                            take(ns, ne)
                        j += 1
                        if a == "-e":
                            pattern_seen = True
                elif not pattern_seen:                  # 第一个非选项参数是模式
                    pattern_seen = True
                    if invert:
                        take(s, e)
                j += 1
        elif name == "find":
            negate = False
            prune = any(a[0] == "-prune" for a in args)
            j = 0
            while j < len(args):
                a, s, e = args[j]
                if a in ("-not", "!"):
                    negate = True
                elif a in ("-path", "-name", "-wholename", "-iname", "-regex", "-iregex"):
                    if j + 1 < len(args):
                        if negate or prune:
                            take(*args[j + 1][1:])
                        j += 1
                    negate = False
                elif not a.startswith("-"):
                    negate = False
                j += 1
    return sorted(spans)


# 评审不允许的低档：按模型名里的档位词判（不含供应商前缀以外的信息）
_LOW_TIERS = (
    ("economy", "低配 economy"), ("eco", "eco"), ("-free", "免费 free"), ("free-", "免费 free"),
    ("mini", "mini"), ("lite", "lite"),("haiku", "haiku"),
)


def model_tier(model: str) -> str:
    """模型名命中已知低档时返回档位说明，否则空串。"""
    m = str(model or "").lower()
    for word, label in _LOW_TIERS:
        if word in m:
            return label
    return ""


def _model_key(model: str) -> str:
    """模型档位比较用的规范名：去掉供应商前缀（`deepseek/deepseek-v4.1-flash` 与
    `deepseek-v4.1-flash` 是同一个模型，旧实现按整串比较把它们判成不同档）。"""
    return str(model or "").strip().rsplit("/", 1)[-1].lower()


def _norm_ws(text: str) -> str:
    """忽略行尾空白、末尾换行与不换行空格之后的文本。只动空白，不动任何可见字符。"""
    lines = [ln.rstrip().replace("\xa0", " ") for ln in text.replace("\r\n", "\n").split("\n")]
    while lines and not lines[-1]:
        lines.pop()
    return "\n".join(lines)


_ID_CHAR = re.compile(r"[\w.#-]")


def _id_boundary(s: str, n: int) -> bool:
    """`s` 的第 n 个字符起不再是 id 的一部分（id 由字母数字、下划线、中文、`.`、`#`、`-` 组成）。"""
    return n >= len(s) or not _ID_CHAR.match(s[n])


def uncovered_ranges(ranges: list[tuple[int, int]], lo: int, hi: int) -> list[tuple[int, int]]:
    """[lo, hi] 里没被 ranges 覆盖的行段，由小到大。"""
    out: list[tuple[int, int]] = []
    cur = lo
    for a, b in sorted(ranges):
        if b < cur:
            continue
        if a > cur:
            out.append((cur, min(a - 1, hi)))
        cur = max(cur, b + 1)
        if cur > hi:
            break
    if cur <= hi:
        out.append((cur, hi))
    return out


def format_ranges(ranges: list[tuple[int, int]], limit: int = 6) -> str:
    parts = [f"{a}" if a == b else f"{a}–{b}" for a, b in ranges[:limit]]
    if len(ranges) > limit:
        parts.append(f"…（共 {len(ranges)} 段）")
    return "、".join(parts) or "无"


def finding_id_(doc: str, location: str, claim: str, unit: str = "") -> str:
    norm = re.sub(r"[\s，。；、,.;:：]+", "", claim.lower())[:80]
    # 同一篇里 outline 与正文可能都有 §1.1；unit 进哈希，避免两条 finding 合成一条。
    h = hashlib.sha256(f"{doc}|{unit}|{location}|{norm}".encode("utf-8")).hexdigest()[:12]
    return f"F-{h}"


def resolve_cites(cites: list[str], entries, unit_key: str,
                  pos_blobs) -> set[str] | None:
    """从 verdict/finding 的「依据」文本里提取真实存在的条目 id。

    评审者常在引用后加说明（`scope#ML-3（与 03 同题）`、`对照 §1.3, fact#F1`），
    所以按 id 模式提取而不是整串比较；**能认出几个就用几个**——某一段认不出
    （标题片段、说明文字）只丢弃那一段，不再让整条 verdict 作废。
    一个条目都提不出来时返回 None：依据集不能被散文架空。
    """
    out: set[str] = set()
    # 可写的引用形态 → 规范 id。上游位置在 entries 里的键是 `<单元>:<位置 id>`，评审者按提示
    # 写全键（`code:§Ch2. 四条不变量`），也常只写冒号后面的位置 id。
    forms: dict[str, str] = {}
    for k in entries:
        forms.setdefault(k, k)
        if ":" in k:
            forms.setdefault(k.split(":", 1)[1], k)
    for k in pos_blobs:
        if ":" in k:
            forms.setdefault(k.split(":", 1)[1], k.split(":", 1)[1])
    # 带标题的位置 id 另按编号部分建索引（`code:§Ch4. 接缝声明` → `§Ch4`）。提示教评审者把
    # 上游位置写成 `ik:§N.M`，评审者照写 `code:§Ch4`、或在标题后接说明（`code:§Ch3. 决策清单：
    # P-3 …`）时，上面的精确/前缀规则都对不上：verdict 行作废，写在 finding 的依据里则整份
    # 作废（2026-12-04 回放历史账本：44 份里 3 份）。编号后面必须紧跟非 id 字符，且同一编号
    # 只认唯一命中——`§Ch2x` 不是 `§Ch2`，两个上游都有 `§Ch2` 时不猜。
    by_num: dict[str, set[str]] = {}
    for form, canon in forms.items():
        num = _cite_numpart(form)
        if num is None or num == form or re.match(r"[\w-]", form[len(num):]):
            continue
        by_num.setdefault(num.rsplit(":", 1)[-1], set()).add(canon)
    for c in cites:
        facts, scopes, secs = positions.normalize_citations(c)
        cand = facts | scopes | secs
        exact = c.strip()
        if exact:
            # 原样片段也要参与前缀归一：标题类 cite 的 `§N` 会先被
            # normalize_citations 截成小节号（`§01-design.v4` → `§01`），
            # 只靠改写后的候选会丢掉标题前缀。
            cand.add(exact)
        for x in cand:
            if x in entries or f"{unit_key}:{x}" in pos_blobs:
                out.add(x)
                continue
            # 上游位置在 entries 里的键是 `<上游单元>:<位置 id>`；评审者按提示写成
            # `scope:§1.1` 或 `scope:scope#纳入范围`。按后缀归一，避免把上游位置
            # 引用整条判无效。
            hit = next((k for k in entries if k.endswith(":" + x)), None)
            if hit:
                out.add(hit)
                continue
            # 设计文档的标题条目形如 `§01-design.v4 — 副标题`；评审者常只写
            # `§01-design.v4`。唯一前缀命中按标题条目收下。
            pref = [k for k in entries if k.startswith(x + " — ")]
            if len(pref) == 1:
                out.add(pref[0])
                continue
            # 引用也可能是已知 id 加括号/逗号说明（`§Ch2. 四条不变量（I1–I4）`）：
            # 已知 id 是引用的前缀，且下一字符不是 id 字符时收下该条目。
            hit2 = next((k for k in entries
                         if x.startswith(k)
                         and (len(x) == len(k) or x[len(k)] in "（(，,、;； ")), None)
            if hit2:
                out.add(hit2)
                continue
            # 简写：引用只写了带标题位置 id 的编号部分，或编号后接说明。
            if x not in forms:
                num = _cite_numpart(x)
                if num and re.match(r"[\w-]", x[len(num):]):
                    num = None          # 引用里编号后面还接着 id 字符，不是这个编号
                if num:
                    unit_pre = num.rsplit(":", 1)[0] if ":" in num else ""
                    same = [k for k in by_num.get(num.rsplit(":", 1)[-1], ())
                            if not unit_pre or k.startswith(unit_pre + ":")]
                    if len(same) == 1:
                        out.add(same[0])
                        continue
    return out or None


_CITE_NUM = re.compile(r"^(?:[A-Za-z0-9_.-]+:)?(§(?:Ch)?\d+(?:\.\d+)*)")


def _cite_numpart(s: str) -> str | None:
    """带标题的位置 id 的编号部分：`code:§Ch4. 接缝声明` → `code:§Ch4`；`§5.1` → `§5.1`。"""
    m = _CITE_NUM.match(s)
    return m.group(0) if m else None


# ---------------------------------------------------------------------------
# 内建门：每个都配一个必须拒绝的坏样本（tools/wf/samples/），由 selftest 逐个验证
# ---------------------------------------------------------------------------
def _gate_anchors_unique(v: View) -> int:
    """大纲：写了代码锚点的节里，锚点不得全部相同。唯一锚点数 ≥ 这些节数 × 0.6。

    只统计含「代码锚点」字样的节（理论章允许写「代码锚点：无」）。
    """
    anchors: dict[str, set[str]] = {}
    for p in v.required():
        text = p.text(v.lines)
        if "代码锚点" not in text:
            continue
        if re.search(r"代码锚点\s*[:：]\s*无", text):
            continue
        anchors[p.id] = set(re.findall(r"`([\w./-]+:[A-Za-z_]\w*)`", text))
    if not anchors:
        return 0
    flat: set[str] = set()
    for s in anchors.values():
        flat |= s
    need = math.ceil(0.6 * len(anchors))
    return 0 if len(flat) >= need else 1


def _gate_scope_coverage(v: View) -> int:
    """fact：每条 `覆盖: ML-n` 所在的条目里必须有至少一个可解析的 C 锚点；scope 声明的每条主线
    都要被某个 fact 条目覆盖；ML 声明里的反引号对象名必须逐个出现在覆盖该 ML 的条目里
    （C1.8(b)，按标识符匹配，不要求整句照抄）。"""
    text = v.text
    scope_text = v.upstream.get("scope", "")
    covered = set(re.findall(r"覆盖[:：]\s*(ML-\d+)", text))
    declared = set(re.findall(r"^\s*[-*]\s+(ML-\d+)\s*[:：]",
                              scope_text or text, re.M))
    if declared - covered:
        return 1
    if scope_text and covered - declared:
        print("scope-coverage: fact 覆盖了 scope 未声明的主线："
              + ", ".join(sorted(covered - declared)), file=sys.stderr)
        return 1
    for m in re.finditer(r"(?ms)^## (F-?\d+).*?(?=^## |\Z)", text):
        entry = m.group(0)
        if "覆盖" in entry and not re.search(r"minix3/[\w./-]+\.(?:c|h|lds|S)", entry):
            return 1
    scope_text = v.upstream.get("scope", "")
    if not scope_text:
        return 0
    ml_cover: dict[str, str] = {}
    for m in re.finditer(r"(?ms)^## (F-?\d+).*?(?=^## |\Z)", text):
        entry = m.group(0)
        for ml in set(re.findall(r"覆盖[:：]\s*(ML-\d+)", entry)):
            ml_cover[ml] = ml_cover.get(ml, "") + "\n" + entry
    slines = scope_text.split("\n")
    for mid_, pos in positions.scope_entries(scope_text).items():
        ml = mid_.split("#")[-1]
        names: set[str] = set()
        for span in re.findall(r"`([^`]+)`", pos.text(slines)):
            names.update(tok for tok in re.findall(r"[A-Za-z_]\w*", span) if len(tok) >= 3)
        miss = sorted(tok for tok in names
                      if not re.search(rf"\b{re.escape(tok)}\b", ml_cover.get(ml, "")))
        if miss:
            print(f"scope-coverage: {ml} 声明的对象名未在 fact 覆盖：{', '.join(miss[:8])}",
                  file=sys.stderr)
            return 1
    return 0


SCOPE_FORBIDDEN = (
    (r"由\s*\S{1,24}\s*(?:写|构建|产生|提供|负责)", "生产者断言"),
    (r"唯一来源|是\s*\S{1,16}\s*的载荷|不是\s*\S{1,16}\s*的载荷", "所有权断言"),
    (r"先于|第二次复制|之后才|在\s*\S{1,16}\s*之前", "时序断言"),
    (r"缺省由\s*\S{1,16}\s*写入|不处理\s*NULL", "缺省断言"),
    (r"暂存在|指向\s*\S{1,16}", "缓冲区归属断言"),
)


def _gate_scope_no_facts(v: View) -> int:
    """scope 只写对象名、锚点、主线一句话、纳入与排除；生产/所有权/时序/缺省/缓冲区归属断言
    一律不写（讨论记录 §11 方案 B，me 裁决 B9）。命中任一类即 FAIL。"""
    text = v.text
    hits = []
    for pat, kind in SCOPE_FORBIDDEN:
        for m in re.finditer(pat, text):
            line = text[:m.start()].count("\n") + 1
            hits.append(f"L{line}:{kind}")
    if hits:
        print("scope-no-facts: " + "；".join(hits[:6]), file=sys.stderr)
        return 1
    return 0


def _gate_three_arch_line(v: View) -> int:
    """大纲：必须有 `三架构: <节坐标 + 一句结论>` 或 `三架构: 无（理由）`（C1.2/C1.3 MUST）。

    只查这一行的存在与形态；它与实际机制是否一致由 instructional 角色判。
    """
    for line in v.lines:
        m = re.match(r"^\s*(?:[-*]\s*)?三架构[:：]\s*(.+?)\s*$", line)
        if not m:
            continue
        body = m.group(1)
        if "已检查" in body and len(body) < 24:
            print("three-arch-line: `三架构:` 只写了「已检查」，必须给坐标与结论", file=sys.stderr)
            return 1
        if body.startswith("无"):
            if re.search(r"[（(].+[）)]", body):
                return 0
            print("three-arch-line: `三架构: 无` 必须带括号理由", file=sys.stderr)
            return 1
        if re.search(r"(?:§|Ch|第)\s*\d", body):
            return 0
        print("three-arch-line: `三架构:` 行缺节坐标（ChN.M / §N.M）", file=sys.stderr)
        return 1
    print("three-arch-line: 大纲没有 `三架构:` 行", file=sys.stderr)
    return 1


INTERNAL_GATES = {
    "anchors_unique": _gate_anchors_unique,
    "scope_coverage": _gate_scope_coverage,
    "scope_no_facts": _gate_scope_no_facts,
    "three_arch_line": _gate_three_arch_line,
}

