<!-- wf5 {"body_sha": "c37f0cb87470d1f42918b1238c54fa50a83f3b1e3628bf6bb2ff89bb880bd9f2", "commit": "45b854f51bdc3c8a3f2028131317a7a925b1e8af", "dispatch": "ses_wf502highecode35codece68a1d6707c0", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r35-be1f5aac/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r35-be1f5aac/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r35", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
- 反例: §Ch2 J2（`k_initial_stktop` 落段）假设栈顶落在低半 `.unpaged_bss`：`mpx.o` 不在 `objcopy` 改名名单，且 `.unpaged_bss` 只收 `unpaged_*.o(.bss COMMON)`，栈只能进高半 `.bss`；`SKIP_BUILD=1 check-layout.sh all` 复跑 L0–L10 全 PASS，反例不成立。核对范围：全部必读文件（含 lib.rs 全文 7557 行）与三架构既有产物的布局断言。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 fact:fact#F1、fact:fact#F3、body-ch12:§1.2、body-ch12:§2.1、body-ch12:§2.4
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、body-ch12:§1.1、body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照 fact:fact#F1、fact:fact#F3、body-ch12:§2.1、body-ch12:§2.3、body-ch12:§2.4、body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照 §02-design.v4、body-ch12:§2.2、body-ch12:§2.4、body-ch12:§2.5
- §Ch4. 衔接声明 OK — 对照 §02-design.v4、body-ch12:§1.3、body-ch12:§2.2A、body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：failures=[]（代码集 12 个 os/**/*.rs 文件；freeze_failures=[]）
- 布局复跑: SKIP_BUILD=1 bash os/kernel-image/check-layout.sh all → CHECK-LAYOUT=PASS（三架构 L0–L10；L9 实测 span 0x400000 = KERN_SIZE）
- C 对位: kernel.lds 两组 AT()、loadfile 的 PF_W|PF_X 过滤、mpx.o 不在 unpaged 名单、pg_mapkernel 按 4MB 向上取整，均与设计陈述一致
- CI 腿: `.github/workflows/kernel-tests.yml` 的 `kernel-layout-assertions` 任务执行 check-layout.sh all；`os/qemu-tests/run_all.sh` 未调用它
- CE-02 告警: 本单元代码集的错误类型（PageSupportError / ElfError / PageTableError）均为内部 typed error，未定义数值 errno；到 ABI 边界的 errno 映射不在本单元

SUBAGENT WORK END
