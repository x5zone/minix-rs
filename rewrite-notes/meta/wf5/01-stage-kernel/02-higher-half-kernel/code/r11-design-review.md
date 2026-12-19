<!-- wf5 {"body_sha": "b616e62c952f726f4a780ec82db4511f918c2d4b86a88244adeda3f1c4d59383", "commit": "7e4d3c335fdad3119f85f24eab7ae2c3cc16fcad", "dispatch": "ses_wf502highecode11designf6255e712e61", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r11-40a87f53/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r11-40a87f53/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r11", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- CE-01: PASS — evidence: 表：CE 机械层 failures: []；grep `#![no_std]`：os/kernel/src/lib.rs、os/kernel-image/src/main.rs、os/kernel-image/src/gates.rs、os/libs/minix-elf/src/lib.rs 均声明，os/arch/src/lib.rs 为 `#![cfg_attr(not(feature = "runtime-window"), no_std)]`；build.rs 是宿主构建脚本，按判据不在 CE-01 范围。
- CE-02: PASS — evidence: 表（Error | errno | C anchor）：[ElfError](os/libs/minix-elf/src/lib.rs) 是解析器内部判别枚举，不带数字 errno，无 C 锚点；[PageSupportError](os/arch/src/arch/paging_ext.rs) 是启动能力事实错误，不带数字 errno，无 C 锚点；ModuleReject（os/kernel-image/src/gates.rs）四个判别变体，不带数字 errno。本单元没有自造错误码或新增 errno 映射。
- CE-03: PASS — evidence: 表：CE 机械层 failures: []；硬件名（PLIC、UART、LAPIC、CR3、CR0、IDT、TSS 等）只出现在 os/arch/** 的实现与启动契约 os/kernel/src/lib.rs 的启动注释里，minix-boot、minix-elf、kernel-image 的通用接口没有硬件机制名。
- CE-04: PASS — evidence: 表（BKL 区间）：arch_boot/kmain 在取得 BKL 之前单线程运行；[idle](os/kernel/src/lib.rs) 在 idle_halt 前释放 BKL、唤醒后重取；[finish_and_restore](os/kernel/src/lib.rs) 在 restore_to_user 前释放。内核共享数据用 Arc/Mutex/Atomic，代码集里没有 Rc/RefCell 跨 CPU。
- CE-05: PASS — evidence: 表：Ch3 的 M-1..M-11 每行都有档位（保留/重设计/[ARCH]）、C 源锚点、理由、备选与否决、当前落点、delta；例：M-4 的落点 [derive_kern_stack_top](os/libs/minix-boot/src/kernel_info.rs) 与 kern_stack_top()、boot_validate_and_prepare 两处调用一致，delta 记「相对上轮无变化」。
- CE-06: PASS — evidence: 表：M-1..M-11 的 delta 均为「相对上轮无变化」或 M-11 的扩写，本轮新增抽象 0，故 SUBTRACTION-TABLE 数据行 0（无占位行）；[HugePages](os/arch/src/arch/paging_ext.rs) 是既有扩展 trait，有 4 个实现（x86_64/arm64/riscv64/mock）和 [arch_boot_impl](os/kernel/src/lib.rs) 的真实 map_huge 调用点。
- CE-07: PASS — evidence: 表：五标签覆盖 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs)（@semantic/@c-anchor/@owner/@failure/@test）与 [run_self_boot](os/kernel-image/src/bootface_common.rs)（同五行）；金样本：「@semantic Receiver-side in-process boot snapshot (memmap/reserved/modules/params + kernel location).」；SAFETY 注释写不变量来源（如 boot_alloc 的 identity 前提）。
- CE-08: PASS — evidence: 表（test | mechanism | assertion | mutation）：kern_size_literals_in_both_bootfaces_are_pinned | KERN_SIZE 字面量 | 两份 bootface 源码都含 0x40_0000 | 改任一字面量即红；test_resume_accepts_consistent_range | 跨镜像 bump 游标 | region/used_bytes 与首个分配 0x7000_3000 | resume 不续游标即红；dtb_bounded_rejects_an_overlap_at_the_kernel_boundary | DTB 与内核跨距不相交 | 边界处允许、重叠一字节拒绝 | 去掉重叠判据即红；test_segment_iter_filesz_exceeds_memsz_is_err | filesz 不大于 memsz | 迭代器报 FileszExceedsMemsz | 去掉该判据即红。J1/J2 的 PT_LOAD 断言由 CI 的 kernel-layout-assertions 腿（check-layout.sh all）覆盖。

（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.4, body-ch12:§2.5
- §Ch1. 核心抽象 OK — 依据: §02-design.v4, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §02-design.v4, fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: §02-design.v4, fact:fact#F1, fact:fact#F4, body-ch12:§2.2
- §Ch4. 衔接声明 OK — 依据: §02-design.v4, body-ch12:§1.3, body-ch12:§2.5

## Probes
- 结构判定: 设计四章（核心抽象/四条不变量/决策清单/衔接声明）与 13 个代码集文件逐项对得上；J1–J4 分别落在链接脚本的 AT()、2 MiB 收口与栈、Step 1–3 建表、三份 higher-half 跳转。
- 未读懂处: 无（28 项必读全部从头读到尾）。
- 可删句: 无（Ch3 每行都带 C 锚点、备选与否决与 delta，删任一行都丢一条决策依据）。
- 回读: 重读 os/kernel/src/lib.rs 的 Step 1–3 与 boot_alloc 的 resume 路径后，M-10/M-11 的落点仍与代码一致。
- 规则判定: CE-01/03/04 机械层无 failure，CE-02/05/06/07/08 逐条给 PASS 与证据；无 P0–P2 finding，五个位置全部 OK。

SUBAGENT WORK END
