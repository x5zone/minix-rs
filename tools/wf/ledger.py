"""ledger — 只追加的事件账本。

整个账本是一个文件 `events.jsonl`：每行一个事件，按 seq 递增，只追加，永不删改。
所有状态（覆盖、未决、收敛）都由 engine 从事件重算，账本里没有「状态」字段可改。

只追加不是靠自觉：verify_append_only() 走一遍 git 历史里这个文件的每个版本，
要求每个旧版本都是新版本的前缀。有过删行或改行，当场报出来。
讨论记录 §27.10 那次误删 109 条事件，在这种账本上第一次就会做不成。
"""
from __future__ import annotations

import fcntl
import json
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

EVENTS = "events.jsonl"


class LedgerError(RuntimeError):
    pass


def _path(ledger_dir: Path) -> Path:
    return Path(ledger_dir) / EVENTS


def read_all(ledger_dir: Path) -> list[dict]:
    p = _path(ledger_dir)
    if not p.is_file():
        return []
    out: list[dict] = []
    with p.open(encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_SH)
        for n, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                ev = json.loads(line)
            except json.JSONDecodeError as exc:
                raise LedgerError(f"{p} 第 {n} 行不是合法 JSON：{exc}") from exc
            out.append(ev)
    seqs = [e.get("seq") for e in out]
    if seqs != list(range(1, len(out) + 1)):
        raise LedgerError("事件 seq 不连续：账本被删过或改过行")
    return out


def append(ledger_dir: Path, kind: str, **payload) -> dict:
    """追加一个事件并返回它。seq 由当前最大 seq 加一得到，调用方不能指定。

    取排他锁后「读一遍校验 seq → 追加一行 → fsync」，两个并发的 plan/result 不会
    写出重复 seq，也不会让读者看到半行。
    """
    p = _path(ledger_dir)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a+", encoding="utf-8") as f:
        fcntl.flock(f, fcntl.LOCK_EX)
        f.seek(0)
        text = f.read()
        events = [json.loads(line) for line in text.splitlines() if line.strip()]
        seqs = [e.get("seq") for e in events]
        if seqs != list(range(1, len(events) + 1)):
            raise LedgerError("事件 seq 不连续：账本被删过或改过行")
        ev = {"seq": len(events) + 1,
              "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
              "kind": kind}
        ev.update(payload)
        f.seek(0, os.SEEK_END)
        f.write(json.dumps(ev, ensure_ascii=False, sort_keys=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
        fcntl.flock(f, fcntl.LOCK_UN)
    return ev


def verify_append_only(ledger_dir: Path, root: Path) -> list[str]:
    """走 git 历史：该文件的每个历史版本都必须是当前版本的前缀。返回违例描述，空表即通过。
    文件从未提交过时不检查（没有历史可查），返回一条说明。"""
    rel = _path(ledger_dir).resolve()
    try:
        rel_posix = str(rel.relative_to(Path(root).resolve()))
    except ValueError:
        return [f"账本不在仓库内，无法按 git 历史核验只追加：{rel}"]
    r = subprocess.run(["git", "log", "--reverse", "--format=%H", "--", rel_posix],
                       cwd=root, capture_output=True, text=True)
    if r.returncode != 0:
        return [f"git log 失败：{r.stderr.strip()[:120]}"]
    commits = [c for c in r.stdout.split() if c]
    if not commits:
        return [f"账本 {rel_posix} 还没有任何提交，只追加未经 git 历史核验"]
    errs: list[str] = []
    prev: bytes | None = None
    for c in commits:
        show = subprocess.run(["git", "show", f"{c}:{rel_posix}"], cwd=root,
                              capture_output=True)
        if show.returncode != 0:
            errs.append(f"提交 {c[:10]} 里读不到账本（可能被删除）：{show.stderr.decode()[:80]}")
            prev = None
            continue
        blob = show.stdout
        if prev is not None and not blob.startswith(prev):
            first_diff = next((i for i, (a, b) in enumerate(zip(prev, blob)) if a != b),
                              min(len(prev), len(blob)))
            line_no = prev[:first_diff].count(b"\n") + 1
            errs.append(f"提交 {c[:10]} 改写或删除了账本的第 {line_no} 行起的内容（不是只追加）")
        prev = blob
    cur = _path(ledger_dir).read_bytes() if _path(ledger_dir).is_file() else b""
    if prev is not None and not cur.startswith(prev):
        errs.append("工作区里的账本相对最后一次提交不是只追加")
    return errs
