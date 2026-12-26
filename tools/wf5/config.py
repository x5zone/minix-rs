"""config — wf5 的全部可调数字、路径与模型策略。

数字都有作者原话或实测出处（见 prompt/WORKFLOW-V5-PLAN.md §1、§6）：
  rounds_max        轮数预算（超出即移交）
  retry_max         同一角色同一轮最多接受几次（含一次纠错、一次换会话重派）
  clean_rounds_needed 作者 2026-12-04：连续两轮没有 P0/P1/P2 即收敛
  open_max          作者 2026-12-04（转作者的条件）：同一条阻断项写了三次「仍成立」
  p3_fix_max_lines  作者 2026-12-05：P3 当轮修；一条 P3 的提交最多带 6 行改动
  default_model     不传 --model 时的默认值；模型不设白名单，传什么用什么，
                    验收逐条核对每条回复是否就是本轮派发指定的那个模型
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def root() -> Path:
    """仓库根。测试用 WF5_ROOT 指向临时仓库；生产就是仓库根。"""
    return Path(os.environ.get("WF5_ROOT", str(ROOT))).resolve()

# 证据（入库）：报告、门记录、完成记录、作者记录
EVIDENCE_DIR = "rewrite-notes/meta/wf5"
# 运行目录（不入库）：任务说明、切片、日志
RUNS_DIR = "tmp/workflow-v5/runs"
# 收货目录（不入库）：评审者只写这里，引擎验收后自己写证据。
# 评审进程对证据树没有写权限——这是「证据只读」最实质的一处。
INTAKE_DIR = "tmp/workflow-v5/intake"
REPLAY_DIR = "tmp/workflow-v5/replay"
PROBE_DIR = "tmp/workflow-v5/probe"

# 轮数预算。D01 试跑（2026-12-08）暴露的真实分布：12 轮里只有 5 轮真正做了
# 评审，其余 7 轮是格式/工具/环境摩擦（报告不被解析器接受、沙箱缺挂载、
# 工具白名单误判）。那些缺口已逐个修掉，但预算已被吃掉，code 单元在
# 0 open finding 的状态下被判 rounds_exhausted，把下游 8 个单元一起堵死。
# 20 = 12 + 8 余量：够覆盖「格式摩擦后再攒两轮洁净」，不改变任何证据规则
# （每轮仍要真实提交、报告仍只读）。
#
# 24 = 20 + 4（2026-12-09）：D01 code 在第 20 轮用满时**内容已收敛**（0 open，
# 只剩两条已修待确认），但收敛本身要两轮洁净才计数。被吞掉的轮次里，一部分是
# 引擎判定缺口（路径展开、`!glob` 排除、未执行的失败调用），一部分是供应商
# 不可用（`Model unavailable` / WebSocket 1006）——两者都不产生证据轮，却把
# 预算耗尽。作者已两次授权提高预算；这次同样只动数字，不改任何证据规则。
#
# 34 = 24 + 10（2026-12-09 04:xx，作者临睡前授权）：code 单元在 24 轮用满时仍有
# 7 条真 finding（1 P2 是 fdt crate 的截断尾元组语义，刚补上拒绝与测试）。
# 每一轮都在产出真问题而非重复，说明内容仍在收敛而非打转；作者明确要求继续跑完。
# 36 = 34 + 2（2026-12-09 22:xx，作者消息 `恢复 code` / `继续 code`）：code 单元
# 34 轮用满时所有 finding 已关闭、门全绿，但 r33 的退役位置 RESOLVED 被
# simulate 误判（引擎 bug，已修 `40c5be94d2`），叠加 r34 之后 qemu 测试内核的
# 构建修复，计数被清零；作者明确要求继续并指定「前面轮次 subq 免费模型、
# 最后一轮 ds」。两轮是收敛所需的最小值，不改任何证据规则。
# 50 = 40 + 10（2026-12-10 04:xx，作者睡前授权「可将 max 修改为 50 再加 10 轮，
# 挂机期间继续循环迭代」）：每一轮都在产出真 finding（r35–r38 共 7 条，含 3 条
# P0-test-missing），说明内容仍在收敛而非打转；10 轮余量用于挂机期间自动迭代，
# 仍不改任何证据规则与收敛判据。
# 55 = 50 + 5（2026-12-10 19:xx）：50 轮用满时 r49 刚把最后 3 条 finding 修完
# （1 P2 测试缺口 + 2 P3 冗余/措辞），要两轮洁净才能 done，纯计数差 2 轮；
# 作者对挂机迭代的授权仍有效，继续只加数字，不加/不改任何证据规则。
# 58 = 55 + 3（2026-12-10 20:xx）：r51/r53 又各收 2–3 条真 finding（含 1 P1、
# 1 P2 GET_KINFO 死字段），每次修完都要两轮洁净；留 3 轮余量覆盖 r54/r55 与
# 一次可能的格式摩擦。仍只动数字。
# 71 = 61 + 10（2026-12-10 23:xx，作者 A1-B 裁决“workflow 改完后再加 10 轮”）：
# E1 纠错、E10/E11 枚举 brief、E14 scope 退役、E17-min 注释门已落地；用 10 轮
# 观察新 brief 下的收敛，不改任何证据规则与收敛判据。r65 时 counter<1 即停轮复核。
# 81 = 71 + 10（2026-12-11 05:xx，作者“r70 后再次授权 10 轮”）：r70 起继续；
# 若到 r80 仍未 counter=2，转风险登记表式有限测试审计，不再“再找一个变异”。
# 91 = 81 + 10（2026-12-11 22:xx，r80 后作者再次授权）：r80 仍收 1 P1 + 3 P2
# 真缺口，先修完；用 r81/r82 收口，不把检查器噪声当内容。
# 101 = 91 + 10（2026-12-13，r91 后同一授权延续）：body-ch12 重收敛使 code
# 作为下游重开；P3 修复与 DTB/loader 真缺口已入库，剩余两轮只做复审收口。
# 103 = 101 + 2（2026-12-14）：body-ch12/Ch3–Ch4 正式稿定稿后 code 再次作为下游
# 重开；code 本身无改动，仅需两轮洁净复核。只加数字，不改证据规则或收敛判据。
ROUNDS_MAX = 111
RETRY_MAX = 2
CLEAN_ROUNDS_NEEDED = 2
OPEN_MAX = 3
P3_FIX_MAX_LINES = 6

# 模型不设白名单：`--model` 传什么就用什么；验收逐条核对每条有实际用量的回复
# 是否就是本轮派发指定的模型。这里只是不传 --model 时的默认值（§15.1 作者决定：
# 改为实际主跑的 coding-entry，不再默认以弱模型 hy4-flash 起轮）。
DEFAULT_MODEL = "magpie/group/coding-entry"

# 思考深度：opencode 用 `provider/model#variant` 表达。档位名由模型目录给出，
# 各家的「最高档」叫法不同（实测会话库里 high / xhigh / max 都在用），所以这里
# 按「已知最高档优先」依次探测：xhigh → max → high；某个不可用时 opencode 报
# `Variant unavailable`（rc=1），引擎换下一个。命中即停，得到该模型可用的最高档。
# 空元组 = 只在显式 --variant 时附加。
THINKING_VARIANTS = ("xhigh", "max", "high")

# 必读的规则文件（所有角色都读）：质量规则不是可选的上下文，它们和 brief 一样是合同。
COMMON_RULES = ("prompt/review-rules/L0.md",)
# 各类单元追加的规则文件：判据原文，评审者必须自己读到。
UNIT_RULES = {
    "doc": ("prompt/review-rules/doc-review.md", "prompt/review-rules/style.md"),
    "seam": ("prompt/review-rules/doc-review.md", "prompt/review-rules/style.md"),
    "design": ("prompt/review-rules/code-review.md",
               "prompt/review-rules/code-excellence.md"),
    "outline": ("prompt/review-rules/outline-review.md",
                "prompt/review-rules/style.md"),
    "scope": ("prompt/review-rules/style.md",),
    "fact": ("prompt/review-rules/style.md",),
}

# 评审者不得读取的路径模式（本单元自己的报告输出除外）。
# 报告与作者记录都是证据：读过别人的证据再写自己的结论，隔离就没了。
FORBIDDEN_PATTERNS = (
    "rewrite-notes/meta/wf5/",
    "rewrite-notes/meta/wf/",
    "rewrite-notes/meta/review/",
    "rewrite-notes/meta/coordination/",
    "rewrite-notes/meta/db/",
    "rewrite-notes/meta/deputy-log.md",
    "/reports/",
)
# 门：容器镜像与宿主 registry（沿用旧引擎的权威配方）
DOCKER_IMAGE = "minix-ci:1.94"
CARGO_REGISTRY = Path.home() / ".cargo" / "registry"

# 报告头的 HTML 注释前缀；一行 JSON，解析比多行键值稳。
HEADER_OPEN = "<!-- wf5 "
HEADER_CLOSE = " -->"


def evidence_dir(doc: str, unit: str) -> str:
    return f"{EVIDENCE_DIR}/{doc}/{unit}"


def report_path(doc: str, unit: str, n: int, role: str) -> str:
    return f"{evidence_dir(doc, unit)}/r{n:02d}-{role}.md"


def intake_path(doc: str, unit: str, n: int, role: str) -> str:
    return f"{INTAKE_DIR}/{doc}/{unit}/r{n:02d}-{role}.md"


def plan_path(doc: str, unit: str, n: int) -> str:
    return f"{evidence_dir(doc, unit)}/r{n:02d}.plan.json"


def gate_dir(doc: str, unit: str) -> str:
    return f"{evidence_dir(doc, unit)}/gates"


def done_path(doc: str, unit: str) -> str:
    return f"{evidence_dir(doc, unit)}/done.json"


def handoff_path(doc: str, unit: str) -> str:
    return f"{evidence_dir(doc, unit)}/handoff.json"


def attempt_path(doc: str, unit: str) -> str:
    """收货失败记录：不是终态，不阻塞下一轮（与 handoff.json 分开）。"""
    return f"{evidence_dir(doc, unit)}/attempts.jsonl"


def author_path(doc: str) -> str:
    return f"{EVIDENCE_DIR}/{doc}/author.jsonl"
