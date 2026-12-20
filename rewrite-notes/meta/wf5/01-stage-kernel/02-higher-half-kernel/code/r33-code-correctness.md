<!-- wf5 {"body_sha": "08d54434fac6019a6c496935bd97143a3c8b37685ace5eefcb7ec4a76347c5f6", "commit": "485485d25b6a45503b5ca29dbfa6c17ea678f3fb", "dispatch": "ses_wf502highecode33codeceee55a2daca3", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r33-374b3162/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r33-374b3162/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r33", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P1] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — `os/kernel-image/src/main.rs:ImageBump::alloc` 交给 `GlobalAlloc` 的 `*mut u8` 由 `&raw const IMAGE_HEAP` 派生，而 `&raw const` 对 `static mut` 只建立共享（只读）借用的 raw 形式，经它写入在 Stacked/Tree Borrows 下是 UB；触发条件是镜像内任意一次堆分配（每次分配都走这一条），后果是编译器可以假定这块内存只读并消除或重排对堆的写 — 把该表达式改成 `(&raw mut IMAGE_HEAP).cast::<u8>()`，地址不变而写权限的来源正确 — 依据: §02-design.v4
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — `os/kernel/src/boot/higher_half.rs` 的模块注释引用 `earm/Makefile`，但 `minix3/minix/kernel/arch/earm/` 下只有 `Makefile.inc`（没有 `Makefile`），失效的 C 源引用让读者找不到对照源 — 改为 `earm/Makefile.inc`，或直接写 `earm/head.S` 与 `earm/mpx.S`
反例: §Ch2.J2 → os/kernel-image/x86_64.ld:.bss — 若删掉 `.bss` 末尾的 `. = ALIGN(0x200000)`，`__image_end` 不再是 2 MiB 的倍数，L5/L9 与链接期 ASSERT 会同时失败；现行三份脚本都保留该收口，所以 J2 的跨距判据成立。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OPEN — 依据: §02-design.v4
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — §02-design.v4, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — §02-design.v4, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — §02-design.v4, §Ch3. 决策清单

## Probes
- CE-01: PASS — evidence: 表：failures: []，warnings: [CE-02, CE-05, CE-06, CE-08]，freeze_failures: []
- 结构判定: 设计 J1–J4、M-1..M-11、Ch4 衔接声明与代码集逐项对照，未发现第二处矛盾；OPEN 只由 P1 决定

SUBAGENT WORK END
