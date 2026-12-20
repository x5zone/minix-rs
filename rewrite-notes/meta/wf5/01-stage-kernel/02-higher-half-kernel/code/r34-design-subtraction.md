<!-- wf5 {"body_sha": "b0e6da9cce4b6a7c51bfbd473a4547d188a4b73da49f6fc8854adb61257521b3", "commit": "a988828df1a3797c9355f2b2ab93fedfc978347d", "dispatch": "ses_wf502highecode34design7cc5a138a1b1", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r34-f5a6ab4f/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r34-f5a6ab4f/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r34", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1, body-ch12:§2
- §Ch1. 核心抽象 OK — 对照: body-ch12:§1, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照: fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 对照: body-ch12:§1.3, body-ch12:§2.5, fact:fact#F1, fact:fact#F2

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件；failures: []；freeze_failures: []
- 删法: os/kernel-image/src/gates.rs:module_gate 家族（module_table_ok / boot_table_addr_ok）— 两个单行谓词各只有一个调用者（place_modules / select_boot_table），候选内联；终态不删：module_table_ok 是“表项数不经 ModuleReject”的结构保证（§Ch4 明示“单独判”，ModuleReject 文档也写明它只有四个可构造变体），boot_table_addr_ok 的“8 字节对齐 + 在 memmap 内”两半由 select_boot_table 的宿主测试钉住；内联只减少行数、不减少概念，还会把语义藏回调用点，净复杂度不降。
- 减法棘轮: 逐项核过设计声明的抽象：HugePages（5 个真实实现：x86_64/arm64/riscv64/mock/SimPaging）、HigherHalf（3 个架构实现 + mock）、BootWindows（3 个调用点，封住空区间/逆序区间与容量越界）、BootAlloc（全局单例 + 隔离实例测试）、PageSize（字节单位 newtype，构造与回读都带校验）、PlacementPool/PreparedJump（封住相邻裸 u64 的位置互换）、PageSupport/BootPageSupport（boot_policy 与 boot_dm 两个消费者）；未发现只有占位理由或“将来可能”的扩展点（paging_ext 的 clear_dirty 只写在文档注释里，未落码）。
- 核对范围: 全量轮，18 个必读文件全文读完（os/kernel/src/lib.rs 7557 行分 7 段、kernel_info.rs 1594 行分 2 段、minix-elf 1223 行）；另用 rg 对全 os/ 统计 PageSupport/HugePages/HigherHalf/module_table_ok 的调用点，并核对 .github/workflows/kernel-tests.yml 的 kernel-layout-assertions 腿与 os/qemu-tests/run_all.sh 是否调用 check-layout.sh。

SUBAGENT WORK END
