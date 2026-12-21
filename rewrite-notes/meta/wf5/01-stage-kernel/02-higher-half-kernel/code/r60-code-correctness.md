<!-- wf5 {"body_sha": "806b4bf871e656cc4bf3d3f85e908ecfd8c210dd3f24818424213d70d3080d14", "commit": "415fb4cfb7ba8d70612778524e1a0622540a8117", "dispatch": "ses_wf502highecode60codeca0281a13776e", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r60-d50df63d/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r60-d50df63d/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r60", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明、fact:fact#F1、body-ch12:§2.1、body-ch12:§2.5
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、fact:fact#F3、body-ch12:§1.1、body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照 §02-design.v4、fact:fact#F1、fact:fact#F3、fact:fact#F4、body-ch12:§2.4
- §Ch3. 决策清单 OK — 对照 §02-design.v4、fact:fact#F1、fact:fact#F2、fact:fact#F4、body-ch12:§2.2A、body-ch12:§2.3、body-ch12:§2.5
- §Ch4. 衔接声明 OK — 对照 §02-design.v4、body-ch12:§1.3、body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：failures 与 freeze_failures 为空，CE-01 不在 warnings（CE-02、CE-05、CE-06、CE-08）中
- 反例: os/kernel-image/x86_64.ld:__image_end — 假设 .bss 末尾的 ALIGN(0x200000) 收口被删：__image_end 落在非 2 MiB 边界，链接期 ASSERT((__image_end - (KERNEL_HIGH_BASE + KERNEL_PHYS_BASE)) % 0x200000 == 0) 立即失败，check-layout.sh 的 L5（ELF 跨距 2 MiB 对齐）与 L9（跨距 == KERN_SIZE）也会在 ELF 上检出，故该反例不可达；同法核对了 J1（三份 .ld 的 AT() 与 check-layout L4）、J3（Step1/2/2b/2c/3 的代码次序）、J4（三份 asm 的换栈跳转与 kmain_verify 的 SP 判据）。
- 回读: 设计点名保留的符号在本篇代码集里都能 grep 到（resume_additive、split_huge、derive_kern_stack_top、module_gate、chosen_property、snapshot、resume_boot_pt_alloc 等），点名删除或并入的（bootface_span_literals_are_pinned、jump_kernel_image_v1、boot_table_addr_ok、BootAlloc 的 Default）在 os/ 下无残留；M-2 的 kernel-layout-assertions CI 腿与 run_all.sh 不调用 check-layout.sh 也按仓库核过。

SUBAGENT WORK END
