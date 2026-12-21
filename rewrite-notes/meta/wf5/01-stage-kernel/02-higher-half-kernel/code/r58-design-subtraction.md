<!-- wf5 {"body_sha": "86a821783fd35832c92e65c8b912fc9d84141329991fed29b39dfbb2a518d9a9", "commit": "5b64a9f863bca01249a46b107c223a5202aed448", "dispatch": "ses_wf502highecode58designcbccce9f4ae2", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r58-72c57143/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r58-72c57143/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r58", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

（无）

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, body-ch12:§2.4
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§2.4, body-ch12:§2.5, fact:fact#F1, fact:fact#F3
- §Ch3. 决策清单 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.3, fact:fact#F4
- §Ch4. 衔接声明 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.3, body-ch12:§2.2A

## Probes

- CE-01: PASS — evidence: 表：failures=[]（代码集 12 个 os/**/*.rs；warnings 只有 CE-02/CE-05/CE-06/CE-08，均非 CE-01）
- 删法: §Ch3（M-5，落点 os/arch/src/arch/paging_ext.rs:trait HugePages） — 整族已核到 map_huge、split_huge、supports_huge_page 与三个能力常量，在 X86_64Paging、AArch64Paging、Riscv64Paging、MockPaging、SimPaging 五处有实现，调用点跨 boot 映射与 DM 规划，删 trait 只能退回各架构分支、把策略与机制重新耦合；单行转发族只有 bootface_common::write_hex（bootface.rs 两处调用），保留理由是两个 face 不必知道 hex 落在 gates 库。
- 覆盖: 代码集全部必读文件已整份读毕（os/kernel/src/lib.rs 7478 行、os/libs/minix-boot/src/kernel_info.rs 1616 行、os/libs/minix-elf/src/lib.rs 1002 行均分段读到最后一行），设计 80 行、fact 29 行、body-ch12 605 行与全部规则文件同样全文读毕。
- 回读: 补读三段长文件后逐项复核，五处位置的结论不变：M-1..M-11 的「当前落点」全部命中，J1–J4 的判据列与本轮代码集一致，未发现需要写的 [P0]–[P3]。
- 结构判定: 设计是契约文档不是教程正文；Ch1 只作索引，Ch2 表带「时刻」列，没有重复按时刻切分的第二张表。
- 未读懂处: 状态行里两条 delta 注记（「x86 的恒真二次断言」「无调用者的 mock 启动助手」）没有符号名，通读代码集后仍无法定位核对；它们不影响任何契约行。
- 缺口: 本轮输入集没有 SUBTRACTION-TABLE，棘轮行数无法对账；已改用代码集逐项清点新增抽象，结论见「删法」探针。

SUBAGENT WORK END
