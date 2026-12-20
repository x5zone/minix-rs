<!-- wf5 {"body_sha": "73bcb8b7bd662ccb2ef59d317c29307a05860eddf81822503601f227694dc993", "commit": "18e8cf6950befc931004f18f92f9cc13c038d849", "dispatch": "ses_wf502highecode41codec79637481cc77", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r41-4b39d40b/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r41-4b39d40b/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r41", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §02-design.v4 — 状态行「代码注释为英文自解释结论」与代码集不符：`SelfBootParams::bump_start` 的文档首行仍在描述已删除的 `kern_size` 字段（“Kernel image span (the constant reconciled by check-layout L9)”），`PlacementPool` 的文档写「three physical addresses」而结构已有五个字段，`MAX_BOOT_WINDOWS` 的文档块前半段实为 `build_bootstrap_root_and_enable` 的函数契约（“On return, paging is enabled …”），该函数自身反而没有文档。 — 删掉这三段残留注释，或把它们移回各自描述的对象。依据: §02-design.v4

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1.1
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — §Ch3. 决策清单, body-ch12:§2.1, body-ch12:§2.2A, body-ch12:§2.3, fact:fact#F1, fact:fact#F4
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, body-ch12:§1.3, body-ch12:§2.0, body-ch12:§2.4

## Probes
- CE-01: PASS — evidence: 表：failures 为空，CE-01 未列入 warnings（warnings 仅 CE-02、CE-05、CE-06、CE-08）
- 反例: §Ch2 J4「SP/PC/FP 断言」 — 生产 higher_half 只断言 SP 的 16 字节对齐；FP 清零与 PC 落点只在 qemu_test 的 kmain_verify 里断言，非测试镜像没有这两条，判据表述强于代码。
- 回读: 必读的 18 个代码文件与规则、设计、fact、body 全部读完；设计 52 行逐条对照代码，除上述注释残留外未发现事实矛盾。

SUBAGENT WORK END
