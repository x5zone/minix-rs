<!-- wf5 {"body_sha": "f07336e797505b89645db224dc35fc362a29e867a0c85f2a4ac958ced240e6e4", "commit": "ff2bf3e1ffa0a9b8e017b11e8bfb6b7f4d6059d0", "dispatch": "ses_wf501bootoutline01design284eb562fbf0", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r01-4fb70d2c/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r01", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "601c4a3bc94323beae1d5763c532457b75efb85195bd311433c0c4ad535ee128", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §3.2 — 字段台账引用不存在的决策编号 P-9/P-10（冻结决策表只有 P-1–P-8 与 P-6-A/P-6-B，GET_KINFO 收窄是 P-7、参数表规约是 P-8），并把 GET_KINFO 写成「五个 used 字段 + 两个 C 布局占位」，而 `KinfoStruct` 实际是五个字段加一个 4 B `_padding`（共 32 B），设计 P-7 也只写一处 4 B 尾部对齐占位 — 把 P-9/P-10 改为 P-7/P-8，把「两个 C 布局占位」改为「一个 4 B 尾部对齐占位」，讲什么、学会什么、教学要点三处同改 — 依据: code:§Ch3. 决策清单, code:§Ch1. 核心抽象
- [P2] §构件声明 — 构件声明写「P-1–P-10 的决策」，但冻结决策表的 ID 只到 P-8（连同 P-6-A/P-6-B 共十行），不存在 P-9/P-10，按编号区间引用会对不上设计 — 改为「P-1–P-8（含 P-6-A/P-6-B）的决策」或「决策表十行决策」 — 依据: code:§Ch3. 决策清单
- [P2] §3.1 — 「`minix3` C 侧仍是 Multiboot」把整个 C 侧说成 Multiboot，而 C 事实只支持 i386 的 Multiboot 路径（earm 端口另走 U-Boot 启动链），fact#F4 也只证明 minix3 无 UEFI — 限定为「minix3 的 i386 C 启动路径仍是 Multiboot」，不要覆盖 ARM 端口 — 依据: fact:fact#F4, code:§Ch1. 核心抽象
- [P2] §3.4 — 把启动期页表分配器的换手归到 P-6，但 P-6 是「三条生产链 + 两条直核辅助面按发送语义收敛」，并不覆盖分配器所有权，决策表里没有分配器换手这一项 — 删去「这属于 P-6 的分配器换手」，按 I3（所有权明确）陈述，或直接引用 `resume_boot_pt_alloc` 的续接语义 — 依据: code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- [P1] §3.7 — 跨镜像接收面的门序写成「在解码时跑 `validate_requiring_sources` + `check_boot_postconditions`，再 store 与建表」，与 D-I4 的「decode/store 后、`resume_boot_pt_alloc`/消费前」相反；`arch_boot_resume_v1` 先把六个分区解码并落进 `.bss` store，再校验，再 `resume_boot_pt_alloc`，最后 `resume_additive` 里才 `store_kernel_info` 与建立 Direct Map — 改为「跨镜像接收面在解码并落 store 之后、`resume_boot_pt_alloc` 与消费之前跑 …」，与 D-I4 同序 — 依据: code:§Ch2. 四条不变量
- [P2] §4.3 — 锚点与「讲什么」都写 `load_kernel_with_loader`，但冻结代码里的符号是 `load_kernel_with_loader_gated`（`os/boot-shim/src/loader.rs`），旧名不存在，读者按锚点找不到 — 锚点与正文改为 `os/boot-shim/src/loader.rs:load_kernel_with_loader_gated` — 依据: code:§Ch3. 决策清单

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — code:§Ch1. 核心抽象, fact:fact#F1
- §本质 / 大纲原则 OK — code:§Ch1. 核心抽象, fact:fact#F1
- §构件声明 OPEN — 依据: code:§Ch3. 决策清单
- §Ch3 大纲（设计决策） OK — code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- §3.1 OPEN — 依据: fact:fact#F4, code:§Ch1. 核心抽象
- §3.2 OPEN — 依据: code:§Ch3. 决策清单, code:§Ch1. 核心抽象
- §3.3 OK — code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.4 OPEN — 依据: code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- §3.5 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §3.6 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §3.7 OPEN — 依据: code:§Ch2. 四条不变量
- §3.8 OK — code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — code:§Ch4. 衔接声明, fact:fact#F1
- §4.1 OK — code:§Ch4. 衔接声明
- §4.2 OK — code:§Ch4. 衔接声明
- §4.3 OPEN — 依据: code:§Ch3. 决策清单
- §4.4 OK — code:§Ch1. 核心抽象
- §4.5 OK — code:§Ch4. 衔接声明
- §4.6 OK — code:§Ch2. 四条不变量
- §4.7 OK — code:§Ch4. 衔接声明, fact:fact#F2
- §4.8 OK — code:§Ch4. 衔接声明
- §4.9 OK — code:§Ch4. 衔接声明
- §审查 OK — code:§Ch1. 核心抽象

## Probes
- 设计陈述核对: 逐条对照 01-design.v4.md 的 P-1–P-8、D-I1–D-I4 与冻结代码符号，差异见 Findings
- 决策编号核对: 大纲引用的 P-6/P-9/P-10 与决策表的实际 ID 不一一对应
- 三架构: §3.6 的 3+2 分组与 P-6 一致，`三架构:` 行带 §3.6 坐标并点明「实现各异、语义同一」
- 代码锚点抽查: KernelInfo、BootStorage、BootHandoffV1、SourceRecord、FileLoader、init/resume_boot_pt_alloc、六个落地区均存在；load_kernel_with_loader 不存在（见 Findings）
- 回读: 被审大纲 151 行全文读过；上游设计 52 行、fact 93 行全文读过

SUBAGENT WORK END
