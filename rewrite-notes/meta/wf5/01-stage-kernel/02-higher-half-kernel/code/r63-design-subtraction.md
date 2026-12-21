<!-- wf5 {"body_sha": "3c61b74f61d42b89216d6ec1acdbda318cc479674d3645ab4a6d50b913c4059a", "commit": "ca6bde3cb379c893e5db20094931fdc4201b2cf2", "dispatch": "ses_wf502highecode63design63f61d247891", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r63-2448eaf6/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r63-2448eaf6/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r63", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch3. 决策清单（M-5 行） — 现有形态：os/arch/src/arch/paging_ext.rs 的模块文档留了「Future extensions: clear_dirty() …」一段将来扩展说明，没有对应方法、实现或调用者 → 替代：整段删除；将来真需要 clear_dirty 时连同需求、C 锚点与测试一起加，当前语义覆盖不减（无代码引用这段说明） — 最小修法：删掉该段注释，不改 trait。 — 依据: §Ch3. 决策清单
- [P3] §Ch3. 决策清单（M-3/M-10 行） — 现有形态：两个私有结构的字段都标了 pub——os/libs/minix-elf/src/lib.rs:Elf64Phdr 的 7 个字段与 os/kernel-image/src/bootface_common.rs:PlacementPool 的 3 个字段；结构本身私有，字段可见性封顶在模块内，pub 无效果 → 替代：去掉这 10 个 pub（构造与读取都在各自模块内），语义覆盖不减（编译器会拒绝任何真实的外部访问） — 最小修法：逐字段删 pub。 — 依据: §Ch3. 决策清单
- [P3] §Ch3. 决策清单（M-3 行） — 现有形态：os/libs/minix-elf/src/lib.rs:PF_R 在 os/ 内没有读者（全仓 grep 只命中声明本身；vfs 的 PF_R 是 coredump 自己的常量），只有 PF_W/PF_X 被 VM 与测试使用 → 替代：删除 PF_R，保留 PF_W/PF_X；读权限的语义仍由 LoadSegment::flags 与 ELF 规范注释表达，语义覆盖不减 — 最小修法：删掉该常量（或给一个真实读者）。 — 依据: §Ch3. 决策清单

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.3, body-ch12:§2.5
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.2, body-ch12:§2.4

## Probes
- 删法: os/arch/src/arch/paging_ext.rs:Future extensions → 删掉该段将来扩展说明（无实现、无调用者）；同文件 HugePages 有 x86_64/arm64/riscv64/Mock 四个仓内实现（另有 VM 的 SimPaging），不是单实现 trait，不内联。
- 减法对账: 本单元设计没有 ## SUBTRACTION-TABLE；手工对账：本轮 delta 只有 M-11 的扩写，无新 trait/newtype/间接层，无占位行；HigherHalf 4 个实现、HugePages 5 个实现，均非单实现 + 单导入者。

SUBAGENT WORK END
