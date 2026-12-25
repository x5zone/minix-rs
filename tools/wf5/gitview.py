"""gitview — wf5 用到的全部 git 操作，带进程内缓存。

状态是 git 的纯函数：同一个仓库、同一个 HEAD、同一份证据目录，答案必须一样。
这里只做薄封装，不做判断。路径一律仓库相对；所有哈希的输入都是相对路径。
"""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path


class GitError(RuntimeError):
    pass


class GitView:
    def __init__(self, root: Path):
        self.root = Path(root)
        self._show: dict[tuple[str, str], str | None] = {}
        self._blob: dict[tuple[str, str], str | None] = {}
        self._msg: dict[str, str] = {}
        self._files: dict[tuple[str, str], list[str]] = {}
        self._numstat: dict[tuple[str, tuple[str, ...] | None], tuple[int, int]] = {}
        self._commits: dict[tuple[str, str], list[str]] = {}
        self._path_commits: dict[tuple[str, str], list[str]] = {}
        self._anc: dict[tuple[str, str], bool] = {}
        self._tree: dict[tuple[str, str], str] = {}
        self._fp_cache: dict[tuple[str, ...], tuple[tuple, str]] = {}
        self._adds: dict[str, list[str]] = {}
        self._parents_cache: dict[str, list[str]] = {}
        self._adds_head: str = ""
        self._amended: set[str] | None = None

    # -- 基本 ---------------------------------------------------------------
    def git(self, *args: str, check: bool = True) -> str:
        r = subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True)
        if check and r.returncode != 0:
            raise GitError(f"git {' '.join(args)} 失败：{r.stderr.strip()[:300]}")
        return r.stdout

    def head(self) -> str:
        return self.git("rev-parse", "HEAD").strip()

    def show(self, rev: str, path: str) -> str | None:
        key = (rev, path)
        if key not in self._show:
            r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=self.root,
                               capture_output=True, text=True)
            self._show[key] = r.stdout if r.returncode == 0 else None
        return self._show[key]

    def blob(self, rev: str, path: str) -> str | None:
        key = (rev, path)
        if key not in self._blob:
            r = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{rev}:{path}"],
                               cwd=self.root, capture_output=True, text=True)
            self._blob[key] = r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None
        return self._blob[key]

    def tree_id(self, rev: str, rel: str) -> str:
        key = (rev, rel)
        if key not in self._tree:
            self._tree[key] = self.git("rev-parse", f"{rev}:{rel}").strip()
        return self._tree[key]

    def root_tree(self, rev: str) -> str:
        """提交的根树对象（`.:` 对根提交不可用，用 ^{tree}）。"""
        key = (rev, "^{tree}")
        if key not in self._tree:
            self._tree[key] = self.git("rev-parse", f"{rev}^{{tree}}").strip()
        return self._tree[key]

    def message(self, rev: str) -> str:
        if rev not in self._msg:
            self._msg[rev] = self.git("log", "-1", "--format=%B", rev)
        return self._msg[rev]

    def subject(self, rev: str) -> str:
        return self.git("log", "-1", "--format=%s", rev).strip()

    def parent(self, rev: str) -> str | None:
        """第一个父提交；根提交返回 None。"""
        out = self._parents(rev)
        return out[1] if len(out) > 1 else None

    def parent_count(self, rev: str) -> int:
        return max(0, len(self._parents(rev)) - 1)

    def parents(self, rev: str) -> list[str]:
        """全部父提交（第一个是主线父）。"""
        return self._parents(rev)[1:]

    def amended_commits(self) -> set[str]:
        """被 `git commit --amend` 替换过的提交（reflog 里带 amend 标记的旧 sha）。

        reflog 一次读全量并按 GitView 缓存：`_gate_record_immutable` 会为很多门记录
        调它，逐记录起子进程会把状态计算拖到几十分钟（D02 seam 实测 1063 份记录）。
        """
        if self._amended is None:
            rr = subprocess.run(["git", "reflog", "--format=%H%x09%gs", "HEAD"],
                                cwd=self.root, capture_output=True, text=True)
            self._amended = {line.partition("\t")[0] for line in rr.stdout.splitlines()
                             if "commit (amend):" in line}
        return self._amended

    def _parents(self, rev: str) -> list[str]:
        if rev not in self._parents_cache:
            out = self.git("rev-list", "--parents", "-n", "1", rev, check=False).split()
            self._parents_cache[rev] = out
        return self._parents_cache[rev]

    def added_commits(self, path: str) -> list[str]:
        """这个路径的引入提交（由旧到新；删除后重加会有多个）。

        一次 `git log --diff-filter=A --name-only` 覆盖整个证据目录，按路径索引；
        逐路径各跑一次全史 log 是全表 3 分钟的主因（13 单元 × 每轮每角色）。
        缓存按 HEAD 校验：长生命周期进程与测试共用 GitView 时，新提交必须让它失效。"""
        prefix = "rewrite-notes/meta/wf5"
        if path.startswith(prefix + "/"):
            cur_head = self.head()
            if self._adds_head != cur_head:
                self._adds.clear()
                self._adds_head = cur_head
                out = self.git("log", "--diff-filter=A", "--format=%H", "--name-only",
                               "--", prefix + "/", check=False)
                cur = ""
                for line in out.splitlines():
                    line = line.strip()
                    if not line:
                        continue
                    if re.fullmatch(r"[0-9a-f]{40}", line):
                        cur = line
                        continue
                    if cur:
                        self._adds.setdefault(line, []).append(cur)
                for k in list(self._adds):
                    self._adds[k].reverse()          # 由旧到新
            return self._adds.get(path, [])
        if path not in self._adds:
            one = self.git("log", "--diff-filter=A", "--format=%H", "--", path, check=False)
            self._adds[path] = [x for x in one.split() if x][::-1]
        return self._adds[path]

    # -- 历史 ---------------------------------------------------------------
    def list_files(self, rev: str, rel_dir: str) -> list[str]:
        key = (rev, rel_dir)
        if key not in self._files:
            out = self.git("ls-tree", "-r", "--name-only", rev, "--", rel_dir + "/")
            self._files[key] = [x for x in out.splitlines() if x.strip()]
        return self._files[key]

    def commits_between(self, a: str, b: str) -> list[str]:
        """(a, b] 之间的提交，由旧到新。a 为空时取 b 之前的全部提交（首次）。"""
        key = (a, b)
        if key not in self._commits:
            rng = f"{a}..{b}" if a else b
            out = self.git("rev-list", "--reverse", rng)
            self._commits[key] = [x for x in out.split() if x]
        return self._commits[key]

    def path_commits(self, rev: str, path: str) -> list[str]:
        """改过 path 的提交，由新到旧（只含 rev 的祖先）。"""
        key = (rev, path)
        if key not in self._path_commits:
            out = self.git("log", "--format=%H", rev, "--", path, check=False)
            self._path_commits[key] = [x for x in out.split() if x]
        return self._path_commits[key]

    def is_ancestor(self, a: str, b: str) -> bool:
        """a 是 b 的祖先（a == b 也算）。"""
        if not a or not b:
            return False
        key = (a, b)
        if key not in self._anc:
            r = subprocess.run(["git", "merge-base", "--is-ancestor", a, b],
                               cwd=self.root, capture_output=True, text=True)
            self._anc[key] = r.returncode == 0
        return self._anc[key]

    def numstat(self, rev: str, paths: tuple[str, ...] | None = None) -> tuple[int, int]:
        """某个提交的增删行数；paths 为空时统计整个提交。"""
        key = (rev, paths)
        if key not in self._numstat:
            args = ["show", "--format=", "--numstat", rev]
            if paths:
                args += ["--", *paths]
            out = self.git(*args, check=False)
            add = dele = 0
            for line in out.splitlines():
                parts = line.split("\t")
                if len(parts) == 3 and parts[0] != "-":
                    add += int(parts[0])
                    dele += int(parts[1])
            self._numstat[key] = (add, dele)
        return self._numstat[key]

    def numstat3(self, rev: str, paths: tuple[str, ...] | None = None) -> tuple[int, int, bool]:
        """(新增, 删除, 是否含二进制)。merge 提交与二进制改动由调用方按「不合格」处理。"""
        args = ["show", "--format=", "--numstat", rev]
        if paths:
            args += ["--", *paths]
        out = self.git(*args, check=False)
        add = dele = 0
        binary = False
        for line in out.splitlines():
            parts = line.split("\t")
            if len(parts) == 3:
                if parts[0] == "-" or parts[1] == "-":
                    binary = True
                else:
                    add += int(parts[0])
                    dele += int(parts[1])
        return add, dele, binary

    def deleted_paths(self, rel_dir: str) -> list[str]:
        """这个目录下被删除/改名过的文件（证据只读性检查）。

        纯改名是 `R100`，`--diff-filter=D` 抓不到；必须把 rename 的源路径也算进来，
        否则把报告 `git mv` 成同目录的 `x.md` 就能让一轮证据消失（第 3 轮 P0）。
        """
        out = self.git("log", "--diff-filter=DR", "--format=", "--name-status", "--",
                       rel_dir + "/", check=False)
        paths: set[str] = set()
        for line in out.splitlines():
            parts = line.split("\t")
            if len(parts) >= 2 and parts[0][:1] in ("D", "R"):
                paths.add(parts[1].strip())
        return sorted(p for p in paths if p)

    def diff_lines(self, a: str, b: str, path: str) -> tuple[list[str], list[str]]:
        """a..b 在这个文件上的新增行与删除行（不含 diff 头）。"""
        out = self.git("diff", "--unified=0", a, b, "--", path, check=False)
        added: list[str] = []
        deleted: list[str] = []
        for ln in out.splitlines():
            if ln.startswith("+++") or ln.startswith("---"):
                continue
            if ln.startswith("+"):
                added.append(ln[1:])
            elif ln.startswith("-"):
                deleted.append(ln[1:])
        return added, deleted

    def changed_paths(self, rev: str, merge_diff: bool = False) -> list[str]:
        """一个提交改了哪些路径。merge 提交默认不列（`-m` 会把两边都列一遍）；
        `merge_diff=True` 时按第一个父提交比（bin/feat 分支的 merge 用）。"""
        args = ["diff-tree", "--no-commit-id", "--name-only", "-r", "--root"]
        if merge_diff:
            args += ["-m"]
        out = self.git(*args, rev, check=False)
        return [x.strip() for x in out.splitlines() if x.strip()]

    def dirty(self, paths: list[str] | None = None) -> list[str]:
        args = ["status", "--porcelain", "-uall"]
        if paths:
            args += ["--", *paths]
        out = self.git(*args)
        return [ln[3:].strip().strip('"') for ln in out.splitlines() if ln.strip()]

    # -- 指纹 ---------------------------------------------------------------
    def worktree_fingerprint(self, rels: list[str]) -> str:
        """一组工作区文件的内容哈希（路径 + 内容），用于规则指纹。

        缓存按 (mtime_ns, size) 校验：同一进程里规则文件被改了，指纹必须跟着变
        （长生命周期进程与测试共用 GitView 时踩过这个坑）。"""
        import hashlib
        key = tuple(sorted(rels))
        sig = []
        for rel in key:
            fp = self.root / rel
            try:
                st = fp.stat()
                sig.append((rel, st.st_mtime_ns, st.st_size))
            except OSError:
                sig.append((rel, 0, 0))
        sig_t = tuple(sig)
        cached = self._fp_cache.get(key)
        if cached is not None and cached[0] == sig_t:
            return cached[1]
        h = hashlib.sha256()
        for rel in key:
            fp = self.root / rel
            h.update(rel.encode("utf-8"))
            if fp.is_file():
                h.update(fp.read_bytes())
            else:
                h.update(b"\0missing")
        out = h.hexdigest()[:16]
        self._fp_cache[key] = (sig_t, out)
        return out


_TRAILER_RE = re.compile(r"^(Refs|P3|Seam-Repair):\s*(.+)$", re.M)
_FID_RE = re.compile(r"F-[0-9a-f]{12}")


def trailers(message: str) -> dict[str, list[str]]:
    """提交说明里的尾注：`Refs: F-…` / `P3: F-…`。同一行可写多个，逗号或空白分隔。"""
    out: dict[str, list[str]] = {}
    for kind, rest in _TRAILER_RE.findall(message or ""):
        ids = _FID_RE.findall(rest)
        if ids:
            out.setdefault(kind, []).extend(ids)
    for k in out:
        seen: list[str] = []
        for x in out[k]:
            if x not in seen:
                seen.append(x)
        out[k] = seen
    return out


# 不可见字符：零宽空格/连接符、BOM、词连接符、软连字符。它们在渲染上与不存在
# 完全一样，但按字节不同——插一个就算「实质改动」、旧引文也能通过 quote_new
# （对抗评审 reproducer：P1 的修复提交只加 U+200B，肉眼无变化，finding 却结清）。
_INVISIBLE = re.compile("[\u00ad\u200b-\u200f\u2060-\u2064\ufeff\u180e]")
_WS = re.compile(r"\s+")


def norm_ws(text: str) -> str:
    return _WS.sub("", _INVISIBLE.sub("", text or ""))
