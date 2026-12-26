"""dispatch — 引擎自己起 opencode 评审会话。

会话号由引擎生成（篇、单元、轮、角色、时间、随机数），首条消息由引擎生成并逐字核对；
主对话不转述任何指令。并发只受机器限制：同一轮的角色同时起，各自写各自的报告。

每个进程都必须带 `--standalone`：不带它的 `opencode run` 会连常驻的后台服务，
命令实际在沙箱外执行（实测：沙箱里 `echo > 仓库/tmp/x` 真的写进了宿主仓库）。
沙箱可用时所有进程都在只读视图里跑（见 sandbox.py）；不可用时 `round` 拒绝派发——
「没有沙箱」不是降级理由，因为写边界只剩启发式。
"""
from __future__ import annotations

import os
import secrets
import shutil
import subprocess
import time
from pathlib import Path

from . import sandbox


def mint(doc: str, unit: str, n: int, role: str) -> str:
    """派发号：opencode 的会话号（ses_ 前缀 + 小写字母数字，全库唯一）。"""
    tag = f"{doc.rsplit('/', 1)[-1][:8]}{unit[:8]}{n:02d}{role[:6]}"
    tag = "".join(ch for ch in tag.lower() if ch.isalnum())[:24]
    return f"ses_wf5{tag}{secrets.token_hex(6)}"


def bootstrap(doc: str, unit: str, role: str, round_id: str, dispatch: str,
              prompt_rel: str, out_rel: str) -> str:
    return "\n".join([
        f"你是 {doc} 的评审角色 {role}，审「{unit}」。本轮 {round_id}；派发 {dispatch}。",
        "第一步：用 Read 工具把下面这份任务说明从头读到尾（不要用 offset/limit 截断），"
        "然后严格按它执行；它就是你这一轮的全部指令：",
        prompt_rel,
        f"报告用 Write 工具写到：{out_rel}",
        "不要向任何人提问，也不要等待后续消息。",
    ]) + "\n"


def correction(errors: list[str]) -> str:
    lines = ["你的报告还不能作为证据。按下面每一条修改报告（仍然写到同一个路径，不要新建别的文件；"
             "改完直接结束）："]
    lines += [f"- {e}" for e in errors[:20]]
    if any("shell 里出现写文件动作" in e for e in errors):
        lines.append("- 不要在 shell 里写文件：报告只用 Write 工具写；临时产物只放在本轮运行目录。")
    if any("用了无法核对动作的工具" in e for e in errors):
        lines.append("- 只用 read/grep/glob/write/edit/bash（以及会话内 note）；"
                     "不要用 execute/subagent/task。")
    return "\n".join(lines) + "\n"


def missing_verdicts_followup(missing: list[str], out_rel: str = "") -> str:
    """细粒度轮的定点补漏消息：只针对缺失的 verdict 位置，不整份报告拒收重跑（§16.5 条件二）。"""
    lines = [
        f"你的报告其余内容已经核对通过，只剩以下 {len(missing)} 个位置还没写 verdict（未给结论），"
        "**必须把这些位置全部补齐后报告才算完整**。不需要重写整份报告，也不用改动其它已有的 Findings 或 Verdicts："
        f"请只用 Edit 工具在 {out_rel or '原报告路径'} 的 `## Verdicts` 节末尾逐个补齐下面这些位置的行，"
        "改完直接结束（最后一行保持 `SUBAGENT WORK END`）：",
    ]
    lines += [f"- {m}" for m in missing]
    lines.append(
        "写法：`- <位置> OK — <上游条目>`；若某个位置有阻断问题，写 finding 行并把该位置写 "
        "`OPEN — F-…`；同段连续的 OK 位置允许合并成一行区间（如 `- §1.1¶1..5 OK — <上游条目>`）"
        "或逗号分隔（如 `- os/kernel/src/lib.rs#foo, os/kernel/src/lib.rs#bar OK — <上游条目>`）。")
    return "\n".join(lines) + "\n"


def with_variant(model: str, variant: str) -> str:
    """把思考深度附加到 opencode 的模型选择器：`provider/model#variant`。"""
    return model if not variant or "#" in model else f"{model}#{variant}"


def variant_unavailable(rc: int, stdout: str, stderr: str) -> bool:
    """opencode 对未知变体报 `Variant unavailable ...`（实测 rc=1）。"""
    return rc != 0 and "Variant unavailable" in (stdout or "") + (stderr or "")


def _opencode_bin() -> str:
    found = shutil.which("opencode")
    if found:
        return found
    cand = Path.home() / ".opencode" / "bin" / "opencode"
    return str(cand) if cand.is_file() else "opencode"


def _argv(model: str, session_id: str, message: str, *, root: Path,
          out_dir: Path | None, role: str, run_dir: Path | None = None) -> list[str]:
    """起一个评审进程的完整命令行：opencode + --standalone（沙箱可用时再包一层 bwrap）。"""
    base = [_opencode_bin(), "run", "--standalone", "--session", session_id,
            "--model", model, "--archived", message]
    if not sandbox.available():
        return base
    empty = Path(root) / "tmp" / ".wf5-empty-mask"
    empty.mkdir(parents=True, exist_ok=True)
    writable = sandbox.writable_areas(root=root, out_dir=out_dir,
                                      run_dir=run_dir, role=role)
    return sandbox.command(root=root, out_dir=None,
                           argv=base, writable=writable, empty_dir=empty)


def run_one(model: str, session_id: str, message: str, cwd: Path,
            timeout: float = 3600, log_path: Path | None = None,
            out_dir: Path | None = None, role: str = "",
            run_dir: Path | None = None) -> dict:
    argv = _argv(model, session_id, message, root=Path(cwd), out_dir=out_dir,
                 role=role, run_dir=run_dir)
    started = time.time()
    try:
        r = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=timeout)
        rc, out, err = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired as exc:
        rc = 124
        out = (exc.stdout or b"").decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        err = f"timeout after {timeout}s"
    if log_path is not None:
        log_path.write_text(f"rc={rc}\n--- stdout ---\n{out}\n--- stderr ---\n{err}\n",
                            encoding="utf-8")
    return {"rc": rc, "stdout": out, "stderr": err, "seconds": round(time.time() - started, 1)}


def run_parallel(jobs: list[dict], cwd: Path, timeout: float = 3600,
                 out_dir: Path | None = None,
                 run_dir: Path | None = None) -> list[dict]:
    """并行起多个会话，等全部结束。jobs: [{model, session, message, log, role}]。"""
    procs = []
    for j in jobs:
        log = j.get("log")
        fh = open(log, "w", encoding="utf-8") if log else subprocess.DEVNULL
        argv = _argv(j["model"], j["session"], j["message"], root=Path(cwd),
                     out_dir=out_dir, role=j.get("role", ""), run_dir=run_dir)
        p = subprocess.Popen(argv, cwd=cwd, stdout=fh, stderr=subprocess.STDOUT, text=True)
        procs.append((j, p, fh))
    results = []
    for j, p, fh in procs:
        try:
            rc = p.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            p.kill()
            try:
                p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                pass
            rc = 124
        finally:
            if fh is not subprocess.DEVNULL:
                fh.close()
        results.append({"role": j.get("role", ""), "session": j["session"], "rc": rc})
    return results
