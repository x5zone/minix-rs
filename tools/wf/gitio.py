"""gitio — 引擎用到的 git 操作，全部是对 `git` 子进程的薄封装。

「被审的是哪一版」的答案是一组内容 blob；commit 只是它们存放的位置。本模块提供：
  head()                      当前 HEAD
  blob_id(rev, path)          某个提交下某文件的内容 blob id（不存在返回 None）
  is_clean(paths)             这些路径在工作区是否与 HEAD 一致（评审读的是工作区，
                              所以要求工作区就是 HEAD 的内容）
  commits_touching(paths, since)  自 since 之后触及这些路径的提交（由旧到新）
  numstat(since, paths)       这些路径自 since 以来的增删行数
"""
from __future__ import annotations

import subprocess
from pathlib import Path


class GitError(RuntimeError):
    pass


def _git(*args: str, root: Path) -> str:
    r = subprocess.run(["git", *args], cwd=root, capture_output=True, text=True)
    if r.returncode != 0:
        raise GitError(f"git {' '.join(args)} 失败：{r.stderr.strip()[:200]}")
    return r.stdout


def head(root: Path) -> str:
    return _git("rev-parse", "HEAD", root=root).strip()


def blob_id(rev: str, path: str, root: Path) -> str | None:
    r = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{rev}:{path}"],
                       cwd=root, capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None


def show(rev: str, path: str, root: Path) -> str | None:
    r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=root, capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def is_clean(paths: list[str], root: Path) -> list[str]:
    """返回与 HEAD 不一致的路径（空表即干净）。未跟踪的文件也算不干净。"""
    if not paths:
        return []
    out = _git("status", "--porcelain", "--", *paths, root=root)
    dirty: list[str] = []
    for line in out.splitlines():
        if line.strip():
            dirty.append(line[3:].strip().strip('"'))
    return dirty


def commits_touching(paths: list[str], since: str, root: Path) -> list[dict]:
    """自 since（不含）之后触及 paths 的提交，由旧到新。每项含 hash、subject、是否触及给定路径。"""
    if not paths:
        return []
    out = _git("log", "--reverse", "--format=%H%x1f%ad%x1f%s", "--date=iso-strict",
               f"{since}..HEAD", "--", *paths, root=root)
    commits: list[dict] = []
    for line in out.splitlines():
        parts = line.split("\x1f")
        if len(parts) == 3:
            commits.append({"hash": parts[0], "date": parts[1], "subject": parts[2]})
    return commits


def numstat(since: str, paths: list[str], root: Path) -> tuple[int, int]:
    """自 since（不含）到 HEAD，这些路径的新增与删除行数。"""
    if not paths or not since:
        return 0, 0
    out = _git("log", "--reverse", "--format=", "--numstat", f"{since}..HEAD", "--", *paths,
               root=root)
    add = dele = 0
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[0] != "-":
            add += int(parts[0])
            dele += int(parts[1])
    return add, dele


def commits_touching_since(iso_time: str, paths: list[str], root: Path,
                           until: str | None = None) -> list[str]:
    """自 since（不含）至 until（不含，可空）之间触及 paths 的提交哈希。"""
    if not paths or not iso_time:
        return []
    args = ["log", "--reverse", "--format=%H", f"--since={iso_time}"]
    if until:
        args.append(f"--until={until}")
    args += ["HEAD", "--", *paths]
    out = _git(*args, root=root)
    return [c for c in out.split() if c]


def commit_diff_paths(commit: str, root: Path) -> list[str]:
    out = _git("diff-tree", "--no-commit-id", "--name-only", "-r", commit, root=root)
    return [l.strip() for l in out.splitlines() if l.strip()]


def commit_numstat_in(commit: str, paths: list[str], root: Path) -> int:
    """该提交在这些路径上的改动行数（增 + 删）。"""
    out = _git("show", "--format=", "--numstat", commit, "--", *paths, root=root)
    total = 0
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) == 3 and parts[0] != "-":
            total += int(parts[0]) + int(parts[1])
    return total


def added_lines_since_time(iso_time: str, paths: list[str] | None, root: Path) -> str:
    """自某个时间点（不含）之后的新增行（不含 diff 头）。

    `paths=None` 表示不限制路径（用于跨篇修复：引文可能落在被修的另一篇里）。
    """
    if paths is not None and not paths or not iso_time:
        return ""
    args = ["log", "-p", "--unified=0", f"--since={iso_time}", "HEAD"]
    if paths is not None:
        args += ["--", *paths]
    out = _git(*args, root=root)
    return "\n".join(l[1:] for l in out.splitlines()
                     if l.startswith("+") and not l.startswith("+++"))


def tree_id(rel: str, root: Path) -> str:
    """HEAD 里某个目录/文件的 git tree id；用于代码门的绑定（os/ 一变，门就过期）。"""
    r = _git("rev-parse", f"HEAD:{rel}", root=root)
    return r.strip()


def numstat_between(base: str, head: str, paths: list[str], root: Path) -> tuple[int, int]:
    """base..head 之间这些路径的新增/删除行数。"""
    if not paths or not base:
        return 0, 0
    out = _git("log", "--reverse", "--format=", "--numstat", f"{base}..{head}", "--", *paths,
               root=root)
    add = dele = 0
    for line in out.splitlines():
        parts = line.split("\t")
        if len(parts) >= 2 and parts[0].isdigit() and parts[1].isdigit():
            add += int(parts[0])
            dele += int(parts[1])
    return add, dele
