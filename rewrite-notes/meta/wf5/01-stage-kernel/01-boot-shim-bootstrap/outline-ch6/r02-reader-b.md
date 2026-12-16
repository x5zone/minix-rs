<!-- wf5 {"body_sha": "1813f65d9fa15e59f542c3a8a0d8bfc80b05b5efc08c58c67c86e8a4df91daf2", "commit": "13f60c0ed04c05c0a5edf3bea7325cb52c7c45b8", "dispatch": "ses_wf501bootoutline02readere7c79e25661e", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch6/r02-4e948b9d/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r02", "rules": "cfea16e1578182cf", "unit": "outline-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P0] §6.1 — 「`raw_serial` 不等待发送侧、不补 `\r`……（如 `[raw]` 行）」只对 x86_64 UEFI 成立：riscv64 的 `raw_serial` 调 `minix_plat::riscv64::early_console::write_str`（os/plat/src/riscv64/early_console.rs:36），该函数在每个 `\n` 前补 `\r`；U-Boot shim 的 `[raw] entering kernel image v1` 实际走 `raw_serial_line`（os/boot-shim/src/uboot_main.rs:512），不带 `\r` 的 `[raw]` 行只是 UEFI 侧。 — 补 riscv64 一行（`write_str` 自动补 `\r`，等待与否由 SBI 控制台决定），并注明 `[raw]` 行的写法按路径不同；或把规则限定为 x86_64 后逐架构、逐路径列例外。 — 依据: §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则
- [P1] §6.2 — 「三条 panic 入口」漏了 U-Boot shim 的 panic handler（os/boot-shim/src/uboot_main.rs:526，前缀「boot-shim(uboot) panic:」，200 字节栈缓冲，`raw_serial`/`raw_serial_line` 输出），而 §6.1 已把 U-Boot shim 列为一条发送路径，读者在那条路径遇到 panic 时本节没有条目可归因。 — 在 ① 之后补一条（消息前缀、缓冲、输出通道、交接前后位置），或把 ① 扩成「boot-shim 的两个 panic 入口」分列 UEFI 与 uboot 前缀。 — 依据: §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则
- [P3] §6.2 — `D-I2`/`D-I3`/`D-I4` 在本节首次出现，而「设计侧 D-I1–D-I4 与 §1.2 接收侧 I1–I4 编号独立」直到 §6.3 才说明，读者可能把 D-I3 误当 I3。 — 把这句说明前移到 §6.2 首次使用处，或放进章首术语候选。 — 依据: §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则
- [P3] §6.1 — 「第二组 `kernel: v0` 与 `### minix-rs kernel-image: resuming high-half boot…`」只点名第二组，前文没有第一组，读者不知道分组依据。 — 给两组都命名（如「shim 侧」/「内核侧」），或去掉「第二组」。 — 依据: §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则

## Verdicts

- §01-boot-shim-bootstrap — Ch6 大纲 OK — §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则
- §构件声明 RESOLVED — F-5f40dca87ac2 — "小结声明：需要 —— 现象→小节路由表；章末落一张现象到 §6.1–§6.5 的路由表。"
- §Ch6 大纲 OK — §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则
- §6.1 OPEN — 依据: §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则
- §6.2 OPEN — 依据: §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则
- §6.3 OK — §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则
- §6.4 RESOLVED — F-5ef868c5bbc7 — "环境前提：宿主 Linux，QEMU 三架构，UEFI 用 OVMF/AAVMF pflash（VARS 复制为可写副本），riscv 用 U-Boot"
- §6.5 OK — §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则
- §审查 OK — §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则

## Probes

- 盲重建分歧: 无；期望节序 §6.1 → §6.2 → §6.3 → §6.4 → §6.5 与实际一致；检验的依赖边 §6.1 → §6.2（先确认 EBS 与路径分界，才能把 panic 归到交接前后）。
- 结构判定: 最强结构风险是 §6.2 的 panic 入口枚举不完整（H1），已写成 [P1]，本节不判 OK。

SUBAGENT WORK END
