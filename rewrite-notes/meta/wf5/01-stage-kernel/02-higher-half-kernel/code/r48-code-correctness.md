<!-- wf5 {"body_sha": "68d7234471cb166aaca9fe10d0c58158bcb9375b6a7420e8b8d6699344eb313b", "commit": "177a2a7d3bd8990d83a37a2996a0b790889f2f7c", "dispatch": "ses_wf502highecode48codec366ccb773c6a", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r48-ac96f3ae/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r48-ac96f3ae/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r48", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
反例: §Ch2/check-layout.sh:L9 + x86_64.ld:ASSERT(__image_end - (KERNEL_HIGH_BASE + KERNEL_PHYS_BASE)) 试图把镜像跨距缩到 2 MiB：三份 `.ld` 的 `<= 0x400000` 只拦超标、不拦偏小，只有 L9 的「实测 span == KERN_SIZE」等值对账会红；实测三架构 span 均为 0x400000，说明 J2 的「2 MiB 对齐」与「同值上界」是两道互补的门。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §02-design.v4
- §Ch2. 四条不变量 OK — §02-design.v4, body-ch12:§1.2, fact:fact#F1
- §Ch3. 决策清单 OK — §02-design.v4, fact:fact#F1, fact:fact#F3, fact:fact#F4
- §Ch4. 衔接声明 OK — §02-design.v4, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件；failures []。
- CE-03: PASS — evidence: 表：failures []（通用层无硬件名；设备标志只在 arch 实现与启动契约）。
- CE-04: PASS — evidence: 表：failures []（内核共享状态用 AtomicU64/SyncUnsafeCell，无 Rc/RefCell 跨 CPU）。
- CE-02/05/06/08: REPORT — 表：warnings 含 CE-02、CE-05、CE-06、CE-08；属 AI/report 语义层，归 design-review，code-correctness 不越界判。
- 回读: check-layout.sh 以 SKIP_BUILD=1 复跑三架构，L0–L10 全 PASS（span 0x400000 = KERN_SIZE；栈 64 KiB 在末段且 top == __bss_end）。
- 未读懂处: 无；lib.rs 7499 行分段读全，C 侧对照只取 kernel.lds、pg_utils.c、pre_init.c、head.S、mpx.S 的相关段。
- 结构判定: 五个位置全部 OK，无 P0–P3 finding；必读 27 项读完。

SUBAGENT WORK END
