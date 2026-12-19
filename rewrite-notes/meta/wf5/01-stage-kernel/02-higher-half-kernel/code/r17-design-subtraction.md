<!-- wf5 {"body_sha": "e93454a2810d0644f8034ac270e9740dfd61cdd4da8503602c60322680eadd58", "commit": "05fb9a6fc2ca6cebce14c829240a18e8131972ed", "dispatch": "ses_wf502highecode17design93c89d09cf11", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r17-3a91957b/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r17-3a91957b/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r17", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, §Ch2, §Ch4, body-ch12:§1.2
- §Ch1. 核心抽象 OK — §Ch1, body-ch12:§1.1, body-ch12:§1.2, fact:fact#F3
- §Ch2. 四条不变量 OK — §Ch2, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5, fact:fact#F1
- §Ch3. 决策清单 OK — §Ch3, body-ch12:§2.2, body-ch12:§2.5, fact:fact#F1, fact:fact#F2, fact:fact#F4
- §Ch4. 衔接声明 OK — §Ch4, body-ch12:§1.3, body-ch12:§2.5, body-ch12:§2.7, fact:fact#F3

## Probes
- 删法: §Ch3/M-5 HugePages（os/arch/src/arch/paging_ext.rs:trait HugePages）逐个成员核对：map_huge 在 Step 2/2b 有大页调用点，split_huge 在 harden_kernel_text 与 VM heap 窗口驱逐有调用点，supports_huge_page 被 detect_boot_page_support 使用，三架构实现加 mock 都在；整块删除会丢大页能力，没有语义覆盖不减的直接写法。
- 减法院其余项: BootWindows、resume_additive、arch_boot_finish、PreparedJump、PlacementPool、SelfBootParams 都是多调用点的单一实现；删掉任一项都要在原处重建同等的边界检查或位置防呆，不是净减法，故保留。
- 减法棘轮: M-1..M-10 的 delta 为「相对上轮无变化」，M-11 为扩写并回应旧 finding；本轮派发未附 SUBTRACTION-TABLE，没有新增抽象行可对账，也没有占位行。
- 教学概念账: 四时刻与 J1–J4 与正文 §1.1/§1.2 同名同义；恒等窗口、DEVICE 属性、大页、2 MiB 收口都是正文已在用的概念，本设计没有引入新词。
- ARCH 三处: §Ch2 段落、os/arch/src/lib.rs:BOOT_IDENTITY_MAP_END、os/kernel/src/lib.rs Step 1–3 已标且口径一致；正文侧按设计声明等 Ch4 的 02 对照。
- CE-01: PASS — evidence: 表：failures 为空，CE-01 不在 warnings
- CE-03: PASS — evidence: 表：failures 为空，CE-03 不在 warnings
- CE-04: PASS — evidence: 表：failures 为空，CE-04 不在 warnings
- CE 表其余: warnings 里的 CE-02/CE-05/CE-06/CE-08 属 report 层，由 design-review 判；本角色没有 FAIL 可报。

SUBAGENT WORK END
