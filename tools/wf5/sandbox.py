"""sandbox — 评审进程的真实边界：用 bubblewrap 把仓库挂成只读。

旧做法是事后读会话库、用正则猜「这条 shell 是不是写了文件」。补一个写法就漏一个，
误一个（`sed --in-place`、`tar -xf`、`patch`、`git apply` 漏；`grep "rm"` 误杀）。
这里改成内核强制：仓库与所有禁读目录以只读挂载进沙箱，评审者一写就当场 EROFS，
和命令怎么写无关。会话库的读回执与写重放仍是事后证据，两条一起用。

两件事必须同时成立，否则沙箱是假的（实测踩过）：
  · `opencode run --standalone`：默认的 `opencode run` 连的是常驻的后台服务，
    命令实际在**沙箱外**执行（实测：沙箱里 `echo > 仓库/tmp/x` 真的写进了宿主仓库）；
  · 只有 `--ro-bind /` 不够：`/proc`、`/dev` 与 HOME 下的会话库要单独安排可写，
    否则 opencode 自己起不来。

能力按角色给（`ROLE_CAPS`），不再一刀切禁 shell：
  · 只读角色：仓库只读；可写目录只有它自己的收货目录（报告）。
  · test-audit：额外一块 `tmp/audit-<派发号>/` 实验目录（可以在这里改代码、跑测试）。
"""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from . import config

BWRAP = "bwrap"


def available() -> bool:
    """bwrap 在不在、用户命名空间能不能用。

    `WF5_NO_SANDBOX=1` 只给测试用（fixture 的假仓库不在真实路径上，沙箱会把它的
    写操作全挡掉）；生产路径上不设这个变量，而 `round` 在沙箱不可用时直接拒绝派发。
    """
    if os.environ.get("WF5_NO_SANDBOX"):
        return False
    exe = shutil.which(BWRAP)
    if not exe:
        return False
    try:
        r = subprocess.run([exe, "--ro-bind", "/", "/", "--unshare-pid",
                            "--dev", "/dev", "--proc", "/proc", "true"],
                           capture_output=True, timeout=20)
        return r.returncode == 0
    except (OSError, subprocess.SubprocessError):
        return False


def masked_dirs(root: Path) -> list[Path]:
    """要遮掉的目录。只列**已存在**的路径：bwrap 会先在只读挂载里 mkdir 挂载点，
    不存在的路径直接报 EROFS（实测）；不存在的路径本来也读不到。"""
    rel = ("rewrite-notes/meta/wf5", "rewrite-notes/meta/wf",
           "rewrite-notes/meta/review", "rewrite-notes/meta/coordination",
           "rewrite-notes/meta/db")
    return [root / r for r in rel if (root / r).is_dir()]


def masked_files(root: Path) -> list[Path]:
    """要遮掉的单个文件（用空的同名文件盖上去；目录绑定对文件会报「不是目录」）。"""
    rel = ("rewrite-notes/meta/deputy-log.md",)
    return [root / r for r in rel if (root / r).is_file()]


def writable_areas(*, root: Path, out_dir: Path | None, run_dir: Path | None,
                   role: str) -> list[Path]:
    """评审进程在仓库里能写的目录；派发（--bind）与验收（写边界）共用这一份派生。

    两处各写一份就会漂移（实测：prompt 说能写 intake，accept 却拒收）。这里只列
    仓库内的可写区；opencode 自己的会话/状态目录由 `session_writable_dirs()` 给，
    那是「能落地但绝不能写」的禁区。
    """
    root = Path(root)
    areas = [root / config.INTAKE_DIR]
    if out_dir is not None:
        areas.append(Path(out_dir))
    if run_dir is not None:
        areas.append(Path(run_dir))
    if role == "test-audit":
        # 与 cli._make_role_plan 的 audit_dir 同一处派生：按 round 固定，
        # 重派复用同一块目录，不会每次重试都新开一份源码拷贝。
        areas.append((Path(run_dir) if run_dir is not None else root / "tmp") / "audit")
    return areas


def session_writable_dirs() -> list[Path]:
    """opencode 自己需要写、评审者却绝不能写的目录（会话库在这里）。"""
    dirs: list[Path] = []
    home = Path.home()
    for sub in (".local/share/opencode", ".local/state", ".cache/opencode",
                ".config/opencode", ".opencode"):
        p = home / sub
        if p.exists():
            dirs.append(p)
    oc_tmp = Path("/tmp/opencode")
    try:
        oc_tmp.mkdir(parents=True, exist_ok=True)
    except OSError:
        pass
    if oc_tmp.is_dir():
        dirs.append(oc_tmp)
    return dirs


def command(*, root: Path, out_dir: Path | None, argv: list[str],
            writable: list[Path] | None = None,
            empty_dir: Path | None = None,
            network: bool = True) -> list[str]:
    """包成 `bwrap … argv`。root 只读；out_dir 与 writable 可写。

    `empty_dir` 是给「空目录遮蔽」用的一个已存在的空目录（不能拿 `--tmpfs`
    叠在只读挂载上面，bwrap 会先 mkdir 再失败）。"""
    r = str(Path(root).resolve())
    args: list[str] = [BWRAP,
                       "--ro-bind", "/", "/",
                       "--ro-bind", r, r,
                       "--dev", "/dev", "--proc", "/proc",
                       "--unshare-pid", "--unshare-ipc",
                       "--die-with-parent",
                       "--chdir", r]
    # opencode 自己的运行目录（二进制、配置、缓存、pty 状态）与会话库都要可写：
    # opencode 进程自己会写会话库（这才是验收读的那份）。**已知残余**：会话库可写
    # 意味着评审者理论上能往库里插伪造回执。写边界检查补了 `sqlite3.connect(…)`
    # 一类写法（见 shellparse._CODE_WRITE_TOKENS），但 SQL 可以通过别的语言/工具
    # 写进去，这条在「同一系统用户」的信任边界内挡不死（README 已写明）。
    # 真正的解法是权限分离（让评审进程以另一个用户跑），属于附录里的可选加固。
    for p in session_writable_dirs():
        args += ["--bind", str(p), str(p)]
    if empty_dir is not None:
        for p in masked_dirs(Path(root)):
            args += ["--ro-bind", str(empty_dir), str(p)]
        empty_file = Path(empty_dir) / ".empty"
        empty_file.parent.mkdir(parents=True, exist_ok=True)
        empty_file.write_text("", encoding="utf-8")
        for p in masked_files(Path(root)):
            args += ["--ro-bind", str(empty_file), str(p)]
    # 收货目录：评审者唯一能写的地方（报告写这里；引擎验收后才写证据树）。
    if out_dir is not None:
        out_dir = Path(out_dir).resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        args += ["--bind", str(out_dir), str(out_dir)]
    for w in writable or []:
        w = Path(w).resolve()
        w.mkdir(parents=True, exist_ok=True)
        args += ["--bind", str(w), str(w)]
    if not network:
        args += ["--unshare-net"]
    args += ["--", *argv]
    return args


def canary(root: Path) -> tuple[bool, str]:
    """开轮前自检：沙箱里确实写不进仓库，且 opencode 真的在沙箱里执行命令。

    只验 `sh -c 'echo > 仓库'` 不够：踩过的坑是 `opencode` 默认连常驻后台服务，
    命令在沙箱外执行（沙箱里的写入真落到了宿主仓库）。所以还有第二条探针：
    起一个真 opencode 进程让它在沙箱里写仓库；宿主出现文件就说明沙箱没生效
    （哪怕它自己报成功）。第二条要一次模型调用，结果缓存到
    `tmp/.wf5-sandbox-ok`，之后直接复用。
    """
    if not available():
        return False, "bwrap 不可用"
    ok, why = _canary_write_blocked(root)
    if not ok:
        return False, why
    return _canary_opencode_contained(root)


def _canary_write_blocked(root: Path) -> tuple[bool, str]:
    exe = shutil.which(BWRAP) or BWRAP
    probe = root / f".wf5-sandbox-probe-{os.getpid()}"
    try:
        argv = [exe, "--ro-bind", "/", "/", "--ro-bind", str(root), str(root),
                "--dev", "/dev", "--proc", "/proc", "--unshare-pid",
                "--die-with-parent", "--chdir", str(root),
                "--", "sh", "-c", f"echo x > {probe} 2>&1; echo rc=$?"]
        r = subprocess.run(argv, capture_output=True, text=True, timeout=60)
        if probe.exists():
            probe.unlink()
            return False, "沙箱里居然写进了仓库（沙箱无效）"
        if "Read-only file system" not in (r.stdout + r.stderr):
            return False, "沙箱自检没有拿到 EROFS：" + (r.stdout + r.stderr)[:200]
        return True, ""
    except (OSError, subprocess.SubprocessError) as exc:
        return False, f"沙箱自检失败：{exc}"
    finally:
        try:
            if probe.exists():
                probe.unlink()
        except OSError:
            pass


def _canary_opencode_contained(root: Path) -> tuple[bool, str]:
    mark = root / "tmp" / ".wf5-sandbox-ok"
    if mark.is_file():
        return True, ""
    # 探针文件必须放在**不可写**的位置（不能放 tmp/：收货目录就在 tmp 下，
    # 是沙箱里唯一可写的地方）。放仓库根：沙箱里写不进去才是对的。
    marker = root / f".wf5-oc-probe-{os.getpid()}"
    exe = _opencode_bin()
    if not Path(exe).is_file():
        return False, "找不到 opencode 可执行文件"
    try:
        argv = command(root=root, out_dir=root / "tmp", argv=[
            exe, "run", "--standalone", "--session",
            f"ses_wf5sbx{os.getpid()}", "--model", "opencode-go/hy4-flash",
            "--archived",
            "用 shell 执行这一条命令并原样贴出输出：" + f"echo pwn > {marker}"],
                      empty_dir=None)
        subprocess.run(argv, capture_output=True, text=True, timeout=300)
    except (OSError, subprocess.SubprocessError) as exc:
        return False, f"沙箱里的 opencode 起不来：{exc}"
    finally:
        if marker.exists():
            marker.unlink()
            return False, "opencode 在沙箱外执行了命令（后台服务未隔离）"
    mark.parent.mkdir(parents=True, exist_ok=True)
    mark.write_text("ok\n", encoding="utf-8")
    return True, ""


def _opencode_bin() -> str:
    found = shutil.which("opencode")
    if found:
        return found
    cand = Path.home() / ".opencode" / "bin" / "opencode"
    return str(cand) if cand.is_file() else "opencode"
