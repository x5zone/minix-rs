"""gitview — wf5 用到的全部 git 操作，带进程内缓存。

状态是 git 的纯函数：同一个仓库、同一个 HEAD、同一份证据目录，答案必须一样。
这里只做薄封装，不做判断。路径一律仓库相对；所有哈希的输入都是相对路径。
"""
from __future__ import annotations

import atexit
import contextlib
import json
import os
import re
import subprocess
from pathlib import Path

_SHA40 = re.compile(r"^[0-9a-f]{40}$")
_SHA40_REC = re.compile(r"^[0-9a-f]{40}\x1e$")


class GitError(RuntimeError):
    pass


class GitView:
    def __init__(self, root: Path):
        self.root = Path(root)
        self._snapshot_head: str = ""
        self._show: dict[tuple[str, str], str | None] = {}
        self._blob: dict[tuple[str, str], str | None] = {}
        self._msg: dict[str, str] = {}
        self._msg_head: str = ""
        self._files: dict[tuple[str, str], list[str]] = {}
        self._numstat: dict[tuple[str, tuple[str, ...] | None], tuple[int, int]] = {}
        self._numstat3: dict[tuple[str, tuple[str, ...] | None], tuple[int, int, bool]] = {}
        self._commits: dict[tuple[str, str], list[str]] = {}
        self._path_commits: dict[tuple[str, str], list[str]] = {}
        self._anc: dict[tuple[str, str], bool] = {}
        self._anc_disk: dict[str, bool] | None = None
        self._anc_dirty: int = 0
        self._tree: dict[tuple[str, str], str] = {}
        self._fp_cache: dict[tuple[str, ...], tuple[tuple, str]] = {}
        self._adds: dict[str, list[str]] = {}
        self._add_blobs: dict[str, list[str]] = {}
        self._path_adds: dict[tuple[str, str], list[str]] = {}
        self._parents_cache: dict[str, list[str]] = {}
        self._adds_head: str = ""
        self._amended: set[str] | None = None
        self._deleted_cache: dict[tuple[str, str], list[str]] = {}
        self._deleted_wf5_head: str = ""
        self._deleted_wf5_pairs: dict[str, list[str]] = {}
        self._changed_paths: dict[str, list[str]] = {}
        self._graph_head: str = ""
        self._parents_map: dict[str, tuple[str, ...]] = {}
        self._topo_idx: dict[str, int] = {}
        self._anc_set: dict[str, set[str]] = {}

    @contextlib.contextmanager
    def at_head(self, head: str):
        """在单次状态计算期间固定 HEAD，免去循环内反复 fork `git rev-parse HEAD`。"""
        prev = self._snapshot_head
        self._snapshot_head = head
        try:
            yield
        finally:
            self._snapshot_head = prev

    def _can_disk_cache(self) -> bool:
        gi = self.root / ".gitignore"
        try:
            return gi.is_file() and "tmp/" in gi.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            return False

    def _anc_cache_path(self) -> Path:
        return self.root / "tmp" / "workflow-v5" / "cache" / "is_ancestor.json"

    def _load_anc_disk(self) -> dict[str, bool]:
        if self._anc_disk is not None:
            return self._anc_disk
        self._anc_disk = {}
        if not self._can_disk_cache():
            return self._anc_disk
        p = self._anc_cache_path()
        try:
            if p.is_file():
                raw = json.loads(p.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    self._anc_disk = {k: bool(v) for k, v in raw.items() if isinstance(k, str)}
        except (OSError, json.JSONDecodeError):
            self._anc_disk = {}
        return self._anc_disk

    def flush_anc_cache(self) -> None:
        if self._anc_dirty <= 0 or self._anc_disk is None or not self._can_disk_cache():
            return
        p = self._anc_cache_path()
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            tmp = p.with_suffix(".tmp")
            tmp.write_text(json.dumps(self._anc_disk, separators=(",", ":")), encoding="utf-8")
            os.replace(tmp, p)
            self._anc_dirty = 0
        except OSError:
            pass

    def _ensure_graph(self, cur_head: str | None = None) -> None:
        """加载当前 HEAD（或 `at_head` 快照 HEAD）的完整祖先图并常驻缓存。

        只维护这一份主图：调用方传入的历史祖先 SHA 本来就在主图内（`in _parents_map` 直接命中），
        不在主图内的 SHA（如其他分支提交、amend 前的孤立提交）不触发重拉图，由调用方回退到
        精确的 `git merge-base` / `rev-list` 子进程并缓存 SHA 对结果（内容寻址不可变）。
        `--topo-order` 保证 `topo_idx[parent] > topo_idx[child]` 恒成立，BFS 可按序号剪枝。
        """
        base = self._snapshot_head or self.head()
        if not base:
            return
        if self._graph_head == base or (self._graph_head and base in self._parents_map):
            return
        out = self.git("rev-list", "--parents", "--topo-order", base, check=False)
        pmap: dict[str, tuple[str, ...]] = {}
        tidx: dict[str, int] = {}
        for idx, line in enumerate(out.splitlines()):
            parts = line.split()
            if not parts:
                continue
            sha = parts[0]
            pmap[sha] = tuple(parts[1:])
            tidx[sha] = idx
        self._parents_map = pmap
        self._topo_idx = tidx
        self._anc_set.clear()
        self._graph_head = base

    def _ancestors_of(self, sha: str) -> set[str]:
        """sha 及其全部祖先集合（在内存祖先图上缓存，供 `commits_between` 精确剪枝）。"""
        if sha not in self._anc_set:
            seen: set[str] = {sha}
            stack = [sha]
            pmap = self._parents_map
            while stack:
                cur = stack.pop()
                for p in pmap.get(cur, ()):
                    if p not in seen:
                        seen.add(p)
                        stack.append(p)
            self._anc_set[sha] = seen
        return self._anc_set[sha]

    def _ensure_messages(self, cur_head: str | None = None) -> None:
        """一次 `git log --format=tformat:%H%x1e%B%x1f -z` 批量拉全史提交说明。"""
        cur_head = cur_head or self.head()
        if self._msg_head == cur_head:
            return
        r = subprocess.run(
            ["git", "log", "--format=tformat:%H%x1e%B%x1f", "-z", cur_head],
            cwd=self.root, capture_output=True, text=True,
        )
        if r.returncode == 0:
            for rec in r.stdout.split("\x00"):
                if not rec or "\x1e" not in rec:
                    continue
                sha, rest = rec.split("\x1e", 1)
                if len(sha) == 40:
                    self._msg[sha] = rest.rstrip("\x1f") + "\n"
        self._msg_head = cur_head

    # -- 基本 ---------------------------------------------------------------
    def git(self, *args: str, check: bool = True) -> str:
        r = subprocess.run(["git", *args], cwd=self.root, capture_output=True, text=True)
        if check and r.returncode != 0:
            raise GitError(f"git {' '.join(args)} 失败：{r.stderr.strip()[:300]}")
        return r.stdout

    def head(self) -> str:
        if self._snapshot_head:
            return self._snapshot_head
        return self.git("rev-parse", "HEAD").strip()

    def _sha(self, rev: str) -> str:
        """把 HEAD / 分支名 / 短 SHA 规范成 40 位 commit SHA，保证缓存键不可变。

        40 位 SHA 零子进程；`at_head` 内的 `HEAD` 也零子进程；其它 ref（分支名/标签/短 SHA）
        每次用 `git rev-parse` 现查（分支名可移动，绝不把 ref 字符串本身写进缓存键）。
        """
        if not rev or rev in ("HEAD", "head"):
            return self.head() if rev else rev
        if _SHA40.match(rev):
            return rev
        if len(rev) == 40 and rev.lower() in self._parents_map:
            return rev.lower()
        r = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}"],
                           cwd=self.root, capture_output=True, text=True)
        out = r.stdout.strip()
        if r.returncode == 0 and _SHA40.match(out):
            return out
        # 非 commit 对象（如 tree/blob sha）也尽量解析成 40 位对象名，保持不可变键
        r2 = subprocess.run(["git", "rev-parse", "--verify", "--quiet", rev],
                            cwd=self.root, capture_output=True, text=True)
        out2 = r2.stdout.strip()
        return out2 if r2.returncode == 0 and _SHA40.match(out2) else rev

    def prefetch_blobs(self, pairs: list[tuple[str, str]]) -> None:
        """用单次 `git cat-file --batch` 批量预取多个 `(rev, path)` 的内容与 blob sha。"""
        pairs = [(self._sha(r), p) for r, p in pairs]
        need = [k for k in dict.fromkeys(pairs) if k not in self._show or k not in self._blob]
        if not need:
            return
        payload = "".join(f"{rev}:{path}\n" for rev, path in need).encode("utf-8")
        r = subprocess.run(["git", "cat-file", "--batch"], cwd=self.root,
                           input=payload, capture_output=True)
        if r.returncode != 0:
            return
        buf = r.stdout
        pos = 0
        n = len(buf)
        for key in need:
            nl = buf.find(b"\n", pos)
            if nl < 0:
                break
            hdr = buf[pos:nl].decode("utf-8", errors="replace")
            pos = nl + 1
            if hdr.endswith(" missing") or hdr.endswith(" ambiguous"):
                self._show[key] = None
                self._blob[key] = None
                continue
            parts = hdr.split()
            if len(parts) < 3 or parts[1] != "blob":
                continue
            sha = parts[0]
            size = int(parts[2])
            raw = buf[pos:pos + size]
            pos += size + 1                  # 跳过对象正文后的单个 '\n'
            self._blob[key] = sha
            try:
                self._show[key] = raw.decode("utf-8")
            except UnicodeDecodeError:
                # 二进制非 UTF-8 文件：与 `git show`（text=True 可能替换或失败）保持可读语义
                self._show[key] = raw.decode("utf-8", errors="replace")
            if pos > n:
                break

    def show(self, rev: str, path: str) -> str | None:
        rev = self._sha(rev)
        key = (rev, path)
        if key not in self._show:
            r = subprocess.run(["git", "show", f"{rev}:{path}"], cwd=self.root,
                               capture_output=True, text=True)
            self._show[key] = r.stdout if r.returncode == 0 else None
        return self._show[key]

    def blob(self, rev: str, path: str) -> str | None:
        rev = self._sha(rev)
        key = (rev, path)
        if key not in self._blob:
            r = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{rev}:{path}"],
                               cwd=self.root, capture_output=True, text=True)
            self._blob[key] = r.stdout.strip() if r.returncode == 0 and r.stdout.strip() else None
        return self._blob[key]

    def blob_matches_add(self, path: str, add_commit: str, head: str) -> bool:
        """判断 path 在 head 的 blob 是否等于它在 add_commit 引入时的 blob（零子进程优先）。"""
        adds = self._adds.get(path)
        add_blobs = self._add_blobs.get(path)
        if adds and add_blobs and len(adds) == len(add_blobs):
            for c, b in zip(adds, add_blobs):
                if c == add_commit:
                    hb = self.blob(head, path)
                    return hb is not None and hb == b
        return self.blob(add_commit, path) == self.blob(head, path)

    def tree_id(self, rev: str, rel: str) -> str:
        rev = self._sha(rev)
        key = (rev, rel)
        if key not in self._tree:
            self._tree[key] = self.git("rev-parse", f"{rev}:{rel}").strip()
        return self._tree[key]

    def root_tree(self, rev: str) -> str:
        """提交的根树对象（`.:` 对根提交不可用，用 ^{tree}）。"""
        rev = self._sha(rev)
        key = (rev, "^{tree}")
        if key not in self._tree:
            self._tree[key] = self.git("rev-parse", f"{rev}^{{tree}}").strip()
        return self._tree[key]

    def message(self, rev: str, head: str | None = None) -> str:
        rev = self._sha(rev)
        if rev not in self._msg:
            self._ensure_messages(head)
        if rev not in self._msg:
            self._msg[rev] = self.git("log", "-1", "--format=%B", rev)
        return self._msg[rev]

    def subject(self, rev: str) -> str:
        return self.message(rev).split("\n", 1)[0].strip()

    def parent(self, rev: str, head: str | None = None) -> str | None:
        """第一个父提交；根提交返回 None。"""
        rev = self._sha(rev)
        if rev in self._parents_map:
            ps = self._parents_map[rev]
            return ps[0] if ps else None
        self._ensure_graph(head)
        if rev in self._parents_map:
            ps = self._parents_map[rev]
            return ps[0] if ps else None
        out = self._parents(rev)
        return out[1] if len(out) > 1 else None

    def parent_count(self, rev: str, head: str | None = None) -> int:
        rev = self._sha(rev)
        if rev in self._parents_map:
            return len(self._parents_map[rev])
        self._ensure_graph(head)
        if rev in self._parents_map:
            return len(self._parents_map[rev])
        return max(0, len(self._parents(rev)) - 1)

    def parents(self, rev: str, head: str | None = None) -> list[str]:
        """全部父提交（第一个是主线父）。"""
        rev = self._sha(rev)
        if rev in self._parents_map:
            return list(self._parents_map[rev])
        self._ensure_graph(head)
        if rev in self._parents_map:
            return list(self._parents_map[rev])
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
        rev = self._sha(rev)
        if rev not in self._parents_cache:
            out = self.git("rev-list", "--parents", "-n", "1", rev, check=False).split()
            self._parents_cache[rev] = out
        return self._parents_cache[rev]

    def added_commits(self, path: str, head: str | None = None) -> list[str]:
        """这个路径的引入提交（由旧到新；删除后重加会有多个）。

        一次 `git log --diff-filter=A --raw --no-abbrev` 覆盖整个证据目录，同时记录
        引入时的 blob sha，免去后续逐文件 `git rev-parse` 校验只读性。
        缓存按 HEAD 校验：长生命周期进程与测试共用 GitView 时，新提交必须让它失效。"""
        prefix = "rewrite-notes/meta/wf5"
        if path.startswith(prefix + "/"):
            cur_head = self._sha(head) if head else self.head()
            if self._adds_head != cur_head:
                if self._adds_head and self.is_ancestor(cur_head, self._adds_head):
                    return [c for c in self._adds.get(path, [])
                            if self.is_ancestor(c, cur_head, head=self._adds_head)]
                self._adds.clear()
                self._add_blobs.clear()
                self._adds_head = cur_head
                out = self.git("log", "--diff-filter=A", "--format=COMMIT %H",
                               "--raw", "--no-abbrev", cur_head, "--", prefix + "/", check=False)
                cur = ""
                for line in out.splitlines():
                    if line.startswith("COMMIT "):
                        cur = line[7:].strip()
                        continue
                    if not cur or not line.startswith(":"):
                        continue
                    meta, _, rel = line.partition("\t")
                    parts = meta.split()
                    if len(parts) >= 5 and rel:
                        self._adds.setdefault(rel, []).append(cur)
                        self._add_blobs.setdefault(rel, []).append(parts[3])
                for k in list(self._adds):
                    self._adds[k].reverse()          # 由旧到新
                    if k in self._add_blobs:
                        self._add_blobs[k].reverse()
            return list(self._adds.get(path, []))
        target = self._sha(head) if head else self.head()
        pkey = (target, path)
        if pkey not in self._path_adds:
            one = self.git("log", "--diff-filter=A", "--format=%H", target, "--", path, check=False)
            self._path_adds[pkey] = [x for x in one.split() if x][::-1]
        return self._path_adds[pkey]

    # -- 历史 ---------------------------------------------------------------
    def list_files(self, rev: str, rel_dir: str) -> list[str]:
        rev = self._sha(rev)
        key = (rev, rel_dir)
        if key not in self._files:
            out = self.git("ls-tree", "-r", rev, "--", rel_dir + "/", check=False)
            paths: list[str] = []
            for line in out.splitlines():
                if not line.strip():
                    continue
                meta, _, rel = line.partition("\t")
                if not rel:
                    continue
                paths.append(rel)
                parts = meta.split()
                if len(parts) >= 3 and parts[1] == "blob":
                    self._blob.setdefault((rev, rel), parts[2])
            self._files[key] = paths
        return self._files[key]

    def commits_between(self, a: str, b: str, head: str | None = None) -> list[str]:
        """(a, b] 之间的提交，由旧到新。a 为空时取 b 之前的全部提交（首次）。"""
        a = self._sha(a) if a else ""
        b = self._sha(b)
        key = (a, b)
        if key not in self._commits:
            if a and b:
                self._ensure_graph(head)
                if a in self._parents_map and b in self._parents_map:
                    if a == b:
                        self._commits[key] = []
                    elif self.is_ancestor(a, b, head=head):
                        anc_a = self._ancestors_of(a)
                        seen: set[str] = set()
                        stack = [b]
                        while stack:
                            cur = stack.pop()
                            if cur in anc_a or cur in seen:
                                continue
                            seen.add(cur)
                            stack.extend(self._parents_map.get(cur, ()))
                        self._commits[key] = sorted(seen, key=lambda x: self._topo_idx[x], reverse=True)
                        return self._commits[key]
            rng = f"{a}..{b}" if a else b
            out = self.git("rev-list", "--reverse", rng)
            self._commits[key] = [x for x in out.split() if x]
        return self._commits[key]

    def path_commits(self, rev: str, path: str) -> list[str]:
        """改过 path 的提交，由新到旧（只含 rev 的祖先）。"""
        rev = self._sha(rev)
        key = (rev, path)
        if key not in self._path_commits:
            out = self.git("log", "--format=%H", rev, "--", path, check=False)
            self._path_commits[key] = [x for x in out.split() if x]
        return self._path_commits[key]

    def is_ancestor(self, a: str, b: str, head: str | None = None) -> bool:
        """a 是 b 的祖先（a == b 也算）。"""
        if not a or not b:
            return False
        a = self._sha(a)
        b = self._sha(b)
        if a == b:
            return True
        key = (a, b)
        if key in self._anc:
            return self._anc[key]
        both_sha = bool(_SHA40.match(a) and _SHA40.match(b))
        if both_sha:
            disk = self._load_anc_disk()
            dk = f"{a} {b}"
            if dk in disk:
                self._anc[key] = disk[dk]
                return self._anc[key]
        self._ensure_graph(head)
        if a in self._parents_map and b in self._parents_map:
            target_idx = self._topo_idx[a]
            if self._topo_idx[b] >= target_idx:
                self._anc[key] = False
                return False
            seen: set[str] = set()
            stack = [b]
            found = False
            while stack:
                cur = stack.pop()
                if cur == a:
                    found = True
                    break
                if cur in seen or self._topo_idx[cur] >= target_idx:
                    continue
                seen.add(cur)
                stack.extend(self._parents_map.get(cur, ()))
            self._anc[key] = found
            return found
        r = subprocess.run(["git", "merge-base", "--is-ancestor", a, b],
                           cwd=self.root, capture_output=True, text=True)
        if r.returncode not in (0, 1):
            return False
        res = r.returncode == 0
        self._anc[key] = res
        if both_sha and self._can_disk_cache():
            disk = self._load_anc_disk()
            disk[f"{a} {b}"] = res
            self._anc_dirty += 1
            if self._anc_dirty == 1:
                atexit.register(self.flush_anc_cache)
            if self._anc_dirty >= 20:
                self.flush_anc_cache()
        return res

    def numstat(self, rev: str, paths: tuple[str, ...] | None = None) -> tuple[int, int]:
        """某个提交的增删行数；paths 为空时统计整个提交。"""
        rev = self._sha(rev)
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
        rev = self._sha(rev)
        key = (rev, paths)
        if key in self._numstat3:
            return self._numstat3[key]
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
        res = (add, dele, binary)
        self._numstat3[key] = res
        return res

    def deleted_paths(self, rel_dir: str, head: str | None = None) -> list[str]:
        """这个目录下被删除/改名过的文件（证据只读性检查）。

        纯改名是 `R100`，`--diff-filter=D` 抓不到；必须把 rename 的源路径也算进来，
        否则把报告 `git mv` 成同目录的 `x.md` 就能让一轮证据消失（第 3 轮 P0）。
        """
        cur_head = self._sha(head) if head else self.head()
        wf5_prefix = "rewrite-notes/meta/wf5"
        if rel_dir == wf5_prefix or rel_dir.startswith(wf5_prefix + "/"):
            root_head = self._snapshot_head or self.head()
            if self._deleted_wf5_head != root_head:
                if self._deleted_wf5_head and self.is_ancestor(root_head, self._deleted_wf5_head):
                    return sorted(
                        p for p, cs in self._deleted_wf5_pairs.items()
                        if p.startswith(rel_dir + "/")
                        and (cur_head == self._deleted_wf5_head
                             or any(self.is_ancestor(c, cur_head) for c in cs))
                    )
                self._deleted_wf5_pairs = {}
                self._deleted_wf5_head = root_head
                out = self.git("log", "--diff-filter=DR", "--format=COMMIT %H",
                               "--name-status", root_head, "--", wf5_prefix + "/", check=False)
                cur = ""
                for line in out.splitlines():
                    if line.startswith("COMMIT "):
                        cur = line[7:].strip()
                        continue
                    if not cur:
                        continue
                    parts = line.split("\t")
                    if len(parts) >= 2 and parts[0][:1] in ("D", "R"):
                        p = parts[1].strip()
                        if p:
                            self._deleted_wf5_pairs.setdefault(p, []).append(cur)
            if cur_head == root_head:
                return sorted(p for p in self._deleted_wf5_pairs
                              if p.startswith(rel_dir + "/"))
            if self.is_ancestor(cur_head, root_head):
                return sorted(
                    p for p, cs in self._deleted_wf5_pairs.items()
                    if p.startswith(rel_dir + "/")
                    and any(self.is_ancestor(c, cur_head) for c in cs)
                )
        key = (cur_head, rel_dir)
        if key not in self._deleted_cache:
            out = self.git("log", "--diff-filter=DR", "--format=", "--name-status",
                           key[0], "--", rel_dir + "/", check=False)
            paths: set[str] = set()
            for line in out.splitlines():
                parts = line.split("\t")
                if len(parts) >= 2 and parts[0][:1] in ("D", "R"):
                    paths.add(parts[1].strip())
            self._deleted_cache[key] = sorted(p for p in paths if p)
        return self._deleted_cache[key]

    def diff_lines(self, a: str, b: str, path: str) -> tuple[list[str], list[str]]:
        """a..b 在这个文件上的新增行与删除行（不含 diff 头）。"""
        a, b = self._sha(a), self._sha(b)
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

    def prefetch_changed_paths(self, revs: list[str]) -> None:
        """用单次 `git log --no-walk=unsorted --stdin` 批量预取多个提交的改动路径。"""
        revs = [self._sha(r) for r in revs if r]
        need = [r for r in dict.fromkeys(revs) if r and r not in self._changed_paths]
        if len(need) <= 1:
            return
        r = subprocess.run(
            ["git", "log", "--no-walk=unsorted", "--stdin",
             "--format=tformat:%H%x1e", "--name-only", "-z"],
            input="\n".join(need) + "\n",
            cwd=self.root, capture_output=True, text=True,
        )
        if r.returncode != 0:
            return
        cur: str | None = None
        for tok in r.stdout.split("\x00"):
            if not tok:
                continue
            if _SHA40_REC.match(tok):
                cur = tok[:-1]
                self._changed_paths[cur] = []
            elif cur is not None:
                p = tok.lstrip("\n")
                if p:
                    self._changed_paths[cur].append(p)

    def changed_paths(self, rev: str, merge_diff: bool = False) -> list[str]:
        """一个提交改了哪些路径。merge 提交默认不列（`-m` 会把两边都列一遍）；
        `merge_diff=True` 时按第一个父提交比（bin/feat 分支的 merge 用）。"""
        rev = self._sha(rev)
        if not merge_diff and rev in self._changed_paths:
            return self._changed_paths[rev]
        args = ["diff-tree", "--no-commit-id", "--name-only", "-r", "--root"]
        if merge_diff:
            args += ["-m"]
        out = self.git(*args, rev, check=False)
        paths = [x.strip() for x in out.splitlines() if x.strip()]
        if not merge_diff:
            self._changed_paths[rev] = paths
        return paths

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
