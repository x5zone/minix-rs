<!-- wf5 {"body_sha": "3e4f99b75c8942b38fc08305ce79f2ab8e569539fc9b6edc14d1f13676830afb", "commit": "63dc6332e225afe34e4e09805fdc41ba209259a5", "dispatch": "ses_wf503kmainscope01scoped1ff364d7a4f", "reads": {"prompt/briefs/scope-auditor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/03-kmain-cstart.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/03-kmain-cstart/scope/r01-fe56aeab/scope-auditor.prompt.md": 1.0}, "role": "scope-auditor", "round": "r01", "rules": "bd09d2a4b7ff84ca", "unit": "scope", "upstream": {}} -->
## Findings
- [P1] scope#本篇主线 — 主线未把保护结构（`prot_init` 重建 GDT/IDT/TSS 与三架构保护结构对照）列为可核对条目，ML-1 的「按来源、所有权与顺序约束」在 C 源无明确落点；而 05–12 篇的排除范围都把「保护结构」归 03 篇，rerank 的 04-kmain-and-protection 也以保护结构为核心，下游会漏讲。 — 最小修法：把 ML-1 改写为具体主线（`cstart` 先 `prot_init` 重建保护结构与页表/选择器，再处理 env 与 `kinfo` 字段），并在可核对锚点补 `minix3/minix/kernel/arch/i386/protect.c:prot_init`。 — 依据: scope#本篇主线, scope#ML-1, scope#可核对锚点, scope#rerank 来源
- [P2] scope#排除范围 — 排除范围只写「调度/IPC 归后续篇」，未指名具体篇（本 stage 有 `10-switch-to-user`、`11-scheduling-primitives`、`12-ipc-core`）；也未写出 `cstart` 后半段（`init_clock`/`intr_init`/`arch_init`）归 05 篇、`cstart` 调用之前的 `kmain` 接收侧动作（`local_cbi`/`kmess` 复制、`boot_procs` 覆盖、板号缺省）归 01 篇，与 05 篇 ML-1、01 篇边界补充不对齐。 — 最小修法：把排除范围改为指名 10/11/12 篇，并补「`cstart` 后半段归 05 篇；`cstart` 之前的 `kmain` 接收侧动作归 01 篇」。 — 依据: scope#排除范围, scope#本篇主线, scope#纳入范围
- [P2] scope#越界检查 — 越界检查只声明不重复 02 篇，未给出「检查过的最强边界风险 + 为什么仍成立」，也未覆盖与 01/05/06/08/10 的边界。 — 最小修法：补一句最强边界风险（与 01/02 共享 `main.c:kmain`、与 05 分 `cstart` 前后半段）及成立理由（01 只认领交接接收，03 认领 `cstart` 前半段与保护结构，后半段归 05，推进细节归 06/08/10）。 — 依据: scope#越界检查, scope#本篇主线, scope#排除范围
- [P3] scope#本篇主线 — ML-2 用 Rust 名 `KernelInfo` 且把常量赋值的 `nr_procs`/`nr_tasks` 写成 `env_get` 填充链，ML-3 以 `cstart` 为主语说「推进到可调度状态」而该推进在 `kmain` 尾段（06/08/10 篇）。 — 最小修法：ML-2 改用 `kinfo_t` 并区分 env 键与常量填充；ML-3 主语改为「`kmain`/`cstart` 路径」或删去「推进到可调度状态」。 — 依据: scope#ML-2, scope#ML-3, scope#本篇主线
- [P3] scope#可核对锚点 — `main.c:kmain` 的括注「保护结构安装入口」不精确：保护结构重建在 `cstart` 调用的 `prot_init` 内，`kmain` 只是调用 `cstart` 的入口；锚点本身真实存在。 — 最小修法：把 `kmain` 括注改为「`cstart` 调用入口」，保护结构括注放到 `cstart` 并补 `protect.c:prot_init`。 — 依据: scope#可核对锚点, scope#本篇主线

## Verdicts
- pre OK — pre, scope#本篇主线, scope#可核对锚点
- scope#本篇主线 OPEN — 依据: scope#ML-1, scope#ML-2, scope#ML-3, scope#本篇主线
- scope#rerank 来源 OK — pre, scope#本篇主线, scope#可核对锚点
- scope#纳入范围 OK — pre, scope#本篇主线, scope#可核对锚点
- scope#排除范围 OPEN — 依据: scope#排除范围, scope#本篇主线, scope#纳入范围
- scope#越界检查 OPEN — 依据: scope#越界检查, scope#本篇主线, scope#排除范围
- scope#可核对锚点 OK — pre, scope#本篇主线, scope#ML-1

## Probes
- 最强边界风险: 01 与 03 共享 `minix3/minix/kernel/main.c:kmain` 锚点，但 01 只认领 `cstart` 调用之前的接收侧动作，03 认领 `cstart` 前半段与保护结构，因此边界仍成立；与 05 的 `cstart` 前后半段分界须在 03 排除范围写明。
- 未读懂处: ML-1 的「按来源、所有权与顺序约束」在 `minix3/minix/kernel/main.c:cstart` 中找不到一一对应的落点。
- 结构判定: 六字段齐全；两个锚点均为 `path:symbol` 且真实存在于 `minix3/`，无 `os/` 路径。

SUBAGENT WORK END
