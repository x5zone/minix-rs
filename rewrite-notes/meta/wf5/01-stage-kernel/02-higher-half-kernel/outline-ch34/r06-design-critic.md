<!-- wf5 {"body_sha": "ec5fb896a12a6006de5f7f07bcdf27c2a46487357428ed367ece84e12f101ea7", "commit": "94b5246473613a31d630a33dee79030d78b7b1e0", "dispatch": "ses_wf502higheoutline06designbfbb9478b850", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch34/r06-59b50311/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r06", "rules": "96a31eba71f10e3f", "unit": "outline-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §3.6/3.7/3.8 映射与跳转契约 — M-11 只写成「Step 1 窗口与 PDE 标志」的要点，没有标出它是 [ARCH] 偏离：C 在 4 GiB 内全铺并置 USER/PWT/PCD，Rust 只铺登记窗口、用 supervisor-only、仅设备窗口置 DEVICE，而设计 §Ch2/§Ch3 与代码 Step 1 都带 [ARCH] 标记，大纲里一处也没有。 — 在 M-11 条目后补 `[ARCH: 最小恒等窗口 + supervisor-only，不继承 C 的 4 GiB 全铺与 USER/PWT/PCD]`，并把 C 的全铺 + USER/PWT/PCD 写成被否决的备选。 — 依据: §3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量, code:§Ch3. 决策清单

## Verdicts
- §02-higher-half-kernel — Ch3&&Ch4 大纲 OK — §本质 / 大纲原则, §构件声明
- §本质 / 大纲原则 OK — code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §构件声明 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §Ch3 大纲（Rust 设计决策） OK — code:§Ch3. 决策清单
- §3.1 OK — code:§Ch3. 决策清单, fact:fact#F1
- §3.2 OK — code:§Ch3. 决策清单, fact:fact#F4
- §3.3 OK — code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.4 OK — code:§Ch3. 决策清单
- §3.5 OK — code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.6/3.7/3.8 映射与跳转契约 OPEN — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §Ch4 大纲（实现详解） OK — code:§Ch4. 衔接声明
- §4.1/4.2 脚本落地与 ELF 摆放 OK — fact:fact#F1, code:§Ch4. 衔接声明
- §4.3/4.4 建根与成对跳转 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §4.5/4.6 完整路径与 C 对照 OK — fact:fact#F3, code:§Ch4. 衔接声明

## Probes
- 已核锚点: 大纲列出的 Rust 锚点 build_bootstrap_root_and_enable、BootAlloc、HigherHalf、resume_additive、arch_boot_resume_v1、jump_to_kmain、kernel_boot_stack_top、compute_kernel_layout、load_segments_into_phys_memory、segment_iter、parse_ehdr、derive_kern_stack_top、HugePages 都能在仓库中找到。
- 三架构对照: 三份 .ld 的 AT() 形态与 §3.1/§4.1 的写法一致（x86_64 减 KERNEL_HIGH_BASE；aarch64/riscv64 减 KERNEL_VIRT_BASE 加 KERNEL_PHYS_BASE），Step2b 在 os/kernel/src/lib.rs 只对 aarch64 开。
- C 对照: head.S 的 multiboot_init 依次 call pre_init、换栈 call kmain；pre_init 先 pg_identity/pg_mapkernel 再 vm_enable_paging，与 §4.5/4.6 的 C 侧顺序一致。
- 未读懂处: 本轮必读材料没有读不懂的地方。
- 可删句: 本轮没有发现可以整句删除而不损失信息的内容。

SUBAGENT WORK END
