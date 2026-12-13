<!-- wf5 {"body_sha": "e6ea402105d6cc6fb834e61d02d27016bb37b333e11a97d51e8ff997a0a61d61", "commit": "444bb74a95043ad7f367d821ab13cfe0569d8438", "dispatch": "ses_wf501bootoutline22instru998e0323de0d", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r22-3ac0a939/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r22", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 — 讲什么与覆盖表把「失败覆盖」当作本节的一项内容，但学会什么只要求复述准备顺序并回指 §3.8 的失败形态，没有可检查问法覆盖「哪条失败臂由 QEMU、宿主谓词还是代码审阅兜底」。 — 在学会什么补一句可检查问法，例如「能说出 DTB magic bad 为什么内核臂不可达、bump 池重叠为什么只能靠代码审阅」，并保留覆盖表作例证。 — 依据: code:§Ch4. 衔接声明
- [P3] §4.5 — 讲什么要求每个 store 讲「容量、写入者、消费字段与为什么必须落地」，教学要点的表格却只列 store/容量/写入者/消费字段，漏掉「为什么必须落地」，照此写会少一列。 — 把「为什么必须落地」并入表格列（或明确写在容量列后的一句），使讲什么与教学要点一致。
- [P3] §4.1 — 直核接收链里的 `arch_boot_impl` 与 `jump_to_kmain` 没有代码锚点（本节锚点只到 `arch_boot_finish`、`store_boot_report`、`arch_boot_resume_v1`、`resume_additive`、`kmain`），读者无法核对「共同下游」的这两个环节。 — 补 `os/kernel/src/lib.rs:arch_boot_impl` 与对应 `jump_to_kmain` 锚点，或注明它们是 arch 实现/关联函数而不单列锚点。

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 对照 §本质 / 大纲原则、code:§Ch3. 决策清单、code:§Ch4. 衔接声明
- §本质 / 大纲原则 OK — 对照 code:§Ch1. 核心抽象、fact:fact#F1
- §构件声明 OK — 对照 §本质 / 大纲原则、code:§Ch4. 衔接声明
- §Ch3 大纲（设计决策） OK — 对照 code:§Ch3. 决策清单
- §3.1 OK — 对照 code:§Ch4. 衔接声明、fact:fact#F4
- §3.2 OK — 对照 code:§Ch1. 核心抽象、code:§Ch3. 决策清单
- §3.3 OK — 对照 code:§Ch1. 核心抽象、code:§Ch2. 四条不变量、fact:fact#F5
- §3.4 OK — 对照 code:§Ch2. 四条不变量、code:§Ch3. 决策清单
- §3.5 OK — 对照 code:§Ch3. 决策清单
- §3.6 OK — 对照 code:§Ch3. 决策清单、fact:fact#F3
- §3.7 OK — 对照 code:§Ch2. 四条不变量
- §3.8 OK — 对照 code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — 对照 code:§Ch4. 衔接声明
- §4.1 OK — 对照 code:§Ch4. 衔接声明、fact:fact#F1
- §4.2 OK — 对照 code:§Ch4. 衔接声明
- §4.3 OK — 对照 code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OPEN — 依据: code:§Ch4. 衔接声明
- §4.4 OK — 对照 code:§Ch2. 四条不变量、code:§Ch4. 衔接声明
- §4.5 OK — 对照 code:§Ch2. 四条不变量
- §4.6 OK — 对照 code:§Ch3. 决策清单、code:§Ch2. 四条不变量
- §4.7 OK — 对照 fact:fact#F1、fact:fact#F2、code:§Ch4. 衔接声明
- §4.8 OK — 对照 code:§Ch4. 衔接声明
- §4.9 OK — 对照 code:§Ch4. 衔接声明
- §审查 OK — 对照 §本质 / 大纲原则、code:§Ch3. 决策清单

## Probes
- 前置缺口: 无外部前置缺口；KernelInfo/BootStorage/BootReport/BootHandoffV1 在 §本质 与 §3.2.1 先定义；§3.7 的 kernel span 到 §4.2 才展开，属章内前向引用。
- 最强结构风险: §3.2.1 同时承载四条不变量、四个类型、字段台账与 P-7/P-9 收窄，工作记忆负荷最高；仍成立：讲什么分三段，三段各有独立学会什么与锚点，失败形态在 §3.8 回收。
- 回读: §4.4 先用「各 .bss store」，§4.5 才给六个落地区；回读确认 §4.4 的学会什么只要求区分两条接收路径，不依赖 store 清单，故不构成依赖倒置。
- 三架构: §3.3 与 §3.6 两行都落在「语义同一」，§3.6 明写「实现各异、语义同一」；§3.3 的差异点各自带 [ARCH] 边界。
- 结构判定: 依赖顺序成立：§3.1 → §3.2 → §3.3 → §3.7 → §3.8；§4.1 → §4.4 → §4.5 → §4.6 → §4.8。

SUBAGENT WORK END
