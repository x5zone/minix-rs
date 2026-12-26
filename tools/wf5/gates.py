"""gates — 内建门（判据在代码里，没有外部工具）与外部门的执行。

内建门沿用旧引擎的四个判据与坏样本；外部门按单元表跑工具。门记录按内容绑定：
记录里存的是被审内容的指纹、上游指纹、规则指纹与门工具自身的哈希，内容不变记录就一直有效。
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

from . import artifact, config, gitview, status, table


def _anchors_unique(art: artifact.Artifact, ups: dict[str, str]) -> int:
    anchors: dict[str, set[str]] = {}
    for p in art.positions:
        text = p.text(art.lines)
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
    return 0 if len(flat) >= math.ceil(0.6 * len(anchors)) else 1


def _scope_coverage(art: artifact.Artifact, ups: dict[str, str]) -> int:
    text = art.text
    scope_text = ups.get("scope", "")

    def _mls(line: str) -> set[str]:
        return set(re.findall(r"ML-\d+", line))

    # 一条 `覆盖:` 行可以写多个主线（`ML-1, ML-2` 或 `ML-1、ML-2`），不要只取第一个。
    covered: set[str] = set()
    for line in re.findall(r"覆盖[:：]\s*([^\n]+)", text):
        covered |= _mls(line)
    declared = set(re.findall(r"^\s*[-*]\s+(ML-\d+)\s*[:：]", scope_text or text, re.M))
    if declared - covered:
        print("scope-coverage: 有主线没被 fact 覆盖：" + ", ".join(sorted(declared - covered)),
              file=sys.stderr)
        return 1
    if scope_text and covered - declared:
        print("scope-coverage: fact 覆盖了 scope 未声明的主线："
              + ", ".join(sorted(covered - declared)), file=sys.stderr)
        return 1
    for m in re.finditer(r"(?ms)^## (F-?\d+).*?(?=^## |\Z)", text):
        entry = m.group(0)
        if "覆盖" in entry and not re.search(r"minix3/[\w./-]+\.(?:c|h|lds|S)", entry):
            print("scope-coverage: 带「覆盖」的条目没有可解析的 C 锚点", file=sys.stderr)
            return 1
    if not scope_text:
        return 0
    ml_cover: dict[str, str] = {}
    for m in re.finditer(r"(?ms)^## (F-?\d+).*?(?=^## |\Z)", text):
        entry = m.group(0)
        for line in re.findall(r"覆盖[:：]\s*([^\n]+)", entry):
            for ml in _mls(line):
                ml_cover[ml] = ml_cover.get(ml, "") + "\n" + entry
    slines = scope_text.split("\n")
    from . import positions as posmod
    for mid_, pos in posmod.scope_entries(scope_text).items():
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


def _scope_no_facts(art: artifact.Artifact, ups: dict[str, str]) -> int:
    text = art.text
    hits = []
    for pat, kind in SCOPE_FORBIDDEN:
        for m in re.finditer(pat, text):
            line = text[:m.start()].count("\n") + 1
            hits.append(f"L{line}:{kind}")
    if hits:
        print("scope-no-facts: " + "；".join(hits[:6]), file=sys.stderr)
        return 1
    return 0


def _three_arch_line(art: artifact.Artifact, ups: dict[str, str]) -> int:
    for line in art.lines:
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


INTERNAL = {
    "anchors_unique": _anchors_unique,
    "scope_coverage": _scope_coverage,
    "scope_no_facts": _scope_no_facts,
    "three_arch_line": _three_arch_line,
}


def _run_internal(name: str, doc: str, unit: table.Unit, gv: gitview.GitView) -> int:
    art = artifact.at(gv, doc, unit, "HEAD")
    if art is None:
        print(f"{name}: 被审对象不存在 {unit.path}", file=sys.stderr)
        return 1
    ups = {}
    for ik in unit.inputs:
        iu = table.units_for(doc).get(ik)
        if iu is not None:
            a = artifact.at(gv, doc, iu, "HEAD")
            ups[ik] = a.text if a else ""
    return INTERNAL[name](art, ups)


_CJK = re.compile(r"[\u4e00-\u9fff]")


def _is_cjk_comment(line: str) -> bool:
    s = line.lstrip()
    return s.startswith("//") and bool(_CJK.search(s))


def _added_cjk_comment_hits(gv: gitview.GitView, base: str, files: list[str]) -> list[str]:
    """`base..HEAD` 新增行里的 CJK 注释（只看新增/修改行，不查预存违规）。"""
    hits: list[str] = []
    for rel in files:
        added, _deleted = gv.diff_lines(base, "HEAD", rel)
        if any(_is_cjk_comment(line) for line in added):
            hits.append(rel)
    return hits


def _code_comment_ascii(gv: gitview.GitView, doc: str, unit: table.Unit,
                        st: status.UnitState | None = None) -> int:
    """E17-min：上一轮之后新增的代码注释必须是英文。

    只看新增行：预存注释由评审者按 finding 处理，不能让未开工的单元在门口就被挡住
    （D02 的 code_set 里已有一条预存中文 `[ARCH]`）。r55 的中文标签就是修法新增的。
    """
    from . import codeset
    if st is not None:
        rounds = st.rounds
    else:
        rounds, errs, _w = status.load_rounds(gv, doc, unit, gv.head())
        if errs:
            rounds = []
    if not rounds:
        return 0
    hits = _added_cjk_comment_hits(gv, rounds[-1].commit,
                                   codeset.ce_files(gv, doc, unit))
    if hits:
        print("code-comment-ascii: 上一轮之后新增的代码注释里出现 CJK，改成英文："
              + ", ".join(hits[:8]), file=sys.stderr)
        return 1
    return 0


def _slice_for_gate(unit: table.Unit, art: artifact.Artifact) -> str:
    if unit.kind in ("doc", "seam") and unit.chapters:
        return artifact.chapter_slice(unit, art.text)
    return art.text


def run(doc: str, key: str, only_fast: bool = True, root: Path | None = None,
        write_records: bool = True, commit: bool = True,
        gv: gitview.GitView | None = None,
        st: status.UnitState | None = None) -> dict:
    """跑门并把记录写进证据目录。返回 {name: rc}。

    只跑 `fast` 门（默认）或全部门；工作区必须干净，否则拒绝。
    传入调用方共享的 `gv` 与 `st` 时，门内不再重算单元状态。"""
    root = Path(root) if root else config.root()
    gv = gv or gitview.GitView(root)
    units = table.units_for(doc)
    unit = units[key]
    if gv.dirty():
        raise RuntimeError("工作区不干净：先提交再跑门")
    head = gv.head()
    rules = status.rules_hash(gv, head=head)
    binding = status.gate_binding(gv, doc, unit, rules, units, head)
    art = artifact.at(gv, doc, unit, head)
    if art is None:
        raise RuntimeError(f"被审对象不存在：{unit.path}")
    slice_text = _slice_for_gate(unit, art)
    out_dir = root / config.gate_dir(doc, key)
    out_dir.mkdir(parents=True, exist_ok=True)
    codeset_path = ""
    if any("{codeset}" in a for g in unit.gates for a in g.argv):
        from . import codeset
        files = codeset.ce_files(gv, doc, unit)
        manifest = {"files": [{"path": str(root / q),
                               "sha": __import__("hashlib").sha256(
                                   (root / q).read_bytes()).hexdigest()}
                              for q in files]}
        cf = root / config.RUNS_DIR / "codeset" / f"{doc.replace('/', '__')}-{key}-{head[:12]}.json"
        cf.parent.mkdir(parents=True, exist_ok=True)
        cf.write_text(__import__("json").dumps(manifest, ensure_ascii=False, indent=1),
                      encoding="utf-8")
        codeset_path = str(cf)
    results: dict[str, int] = {}
    for g in unit.gates:
        if only_fast and not g.fast:
            continue
        tail = ""
        if g.internal == "code_comment_ascii":
            rc = _code_comment_ascii(gv, doc, unit, st=st)
        elif g.internal:
            rc = _run_internal(g.internal, doc, unit, gv)
        else:
            argv = []
            for a in g.argv:
                a = (a.replace("{artifact}", str(root / unit.path))
                      .replace("{root}", str(root))
                      .replace("{cargo_registry}", str(config.CARGO_REGISTRY))
                      .replace("{docdir}", str((root / unit.path).parent))
                      .replace("{codeset}", codeset_path))
                argv.append(a)
            if slice_text != art.text:
                # doc/seam：门只审本章切片
                sdir = root / config.RUNS_DIR / "slices" / doc.replace("/", "__")
                sdir.mkdir(parents=True, exist_ok=True)
                h = __import__("hashlib").sha256(slice_text.encode("utf-8")).hexdigest()[:8]
                sp = sdir / f"{key}-{h}.md"
                sp.write_text(slice_text, encoding="utf-8")
                argv = [x.replace(str(root / unit.path), str(sp)) for x in argv]
            if g.docker and not config.CARGO_REGISTRY.is_dir():
                results[g.name] = 125
                continue
            import subprocess
            try:
                r = subprocess.run(argv, cwd=root, capture_output=True, text=True,
                                   timeout=g.timeout)
                rc = r.returncode
                tail = (r.stdout or "")[-1500:] + (r.stderr or "")[-1500:]
            except subprocess.TimeoutExpired:
                rc, tail = 124, "timeout"
            except OSError as exc:
                rc, tail = 127, f"门工具无法执行：{exc}"
        results[g.name] = rc
        if write_records:
            import json
            rec = {"gate": g.name, "commit": head, "binding": binding, "rc": rc,
                   "at_ns": __import__("time").time_ns(),
                   "at": __import__("time").strftime("%Y-%m-%dT%H:%M:%S%z"),
                   "log": (tail if not g.internal else "")[-2000:]}
            (out_dir / f"{g.name}@{head[:12]}.json").write_text(
                json.dumps(rec, ensure_ascii=False, indent=1), encoding="utf-8")
    if write_records and commit and any(results):
        import subprocess
        subprocess.run(["git", "add", str(out_dir.relative_to(root))], cwd=root, check=True)
        subprocess.run(["git", "commit", "-q", "--no-verify", "-m",
                        f"wf5(gates): {doc} {key} for {head[:12]}"], cwd=root, check=True)
    return results
