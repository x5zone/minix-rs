<!-- wf5 {"body_sha": "f15dcd0932ed3c8f674048d5b432a1ce7670cd25d1b7f22d16b0c2fa40fbce2f", "commit": "5c857c65a288cf511c4cf897b5b7d7f6082b6d79", "dispatch": "ses_wf501bootoutline05instruc8c974b91713", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r05-143990d3/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r05", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P0] §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 — 全篇设计决策清单与实现落点都按 P-1–P-8 组织，设计 P-9（模块长度裁到最后一个 PT_LOAD 文件末端；C 报整个模块文件）在 §构件声明、§3.2.1、§4.2 ⑤ 均无承接 — 把 P-9 补进 Ch3 决策清单、§3.2.1 字段台账与 §4.2 ⑤，并同步顶部编号口径与 Ch3 小结 — 依据: code:§Ch3. 决策清单
- [P0] §构件声明 — 顶部“设计编号口径”与 Ch3 小结只写 P-1–P-8（含 P-6-A/P-6-B），漏了设计 Ch3 的 P-9（模块长度裁到最后一个 PT_LOAD 文件末端；C 报整个模块文件），与已冻结设计契约不符 — 把顶部与小结改为 P-1–P-9，并在 Ch3 小结的读者带走清单里纳入 P-9 — 依据: code:§Ch3. 决策清单
- [P1] §Ch3 大纲（设计决策） — P-9 的模块长度决策在 Ch3 各节无承接：§3.2.1 字段台账只到 memmap/module_list/param_buf/bootstrap_*，§4.2 ⑤ 只写 fill_modules“加载 boot modules”，没有说明 C 报整个模块文件而 Rust 裁到最后一个 PT_LOAD 文件末端 — 在 §3.2.1 的 module_list/boot_modules 行补 P-9 决策（带 [ARCH] 标签），并在 §4.2 ⑤/§4.5 的模块 store 消费说明点出落点 — 依据: code:§Ch3. 决策清单
- [P2] §4.2 — ⑤ 只写“fill_modules 加载 boot modules”，未承接 P-9 的模块长度裁剪，读者无法从动作表看出 C 与 Rust 在模块长度上的可观察差异 — 在 ⑤ 的产出句补“模块长度裁到最后一个 PT_LOAD 文件末端”，并在 §4.5 的 BOOT_MODULE_STORE 消费字段处点出 — 依据: code:§Ch3. 决策清单
- [P2] §3.2 — D-I3 的 UEFI 例外（来源记录由发送侧分类器直接写入 wire arena 的 source 分区，接收侧解码后落 .bss，不经 BootStorage）没有出现在 §3.2.1 的所有权说明或 §3.8 的 D-I3 失败对照里，读者会把 BootStorage 误当成所有来源记录的所有者 — 在 §3.2.1 的 BootStorage 角色句后加 UEFI 例外，并在 §3.8 的 D-I3 反例中标注该例外 — 依据: code:§Ch2. 四条不变量
- [P3] §3.4 — 本节讲 wire 携带 root_page/bump_* 标量，但代码锚点只有 init/resume 分配器，读者要跳到 §4.6 才见 BUMP_NEXT — 在 §3.4 代码锚点补 os/libs/minix-boot/src/handoff_v1.rs:BUMP_NEXT（或 BootHandoffV1） — 依据: code:§Ch1. 核心抽象
- [P3] §3.5 — 本节讲 UefiFileLoader/UbootFileLoader 两种实现，代码锚点只列 UefiFileLoader，UbootFileLoader 没有同节指路 — 补 os/boot-shim/src/opensbi_helpers.rs:UbootFileLoader — 依据: code:§Ch3. 决策清单
- [P3] §4.7 — “语义对照：复制先于使用、来源、所有权、校验顺序”把接收侧 I1 与 D-I2/D-I3/D-I4 混成一句，读者无法判断属于哪组不变量 — 改为“接收侧 I1 复制先于使用；D-I2 来源、D-I3 所有权、D-I4 校验顺序”，或直接列 D-I1–D-I4 — 依据: §本质 / 大纲原则

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OPEN — 依据: code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- §本质 / 大纲原则 OK — 对照 code:§Ch1. 核心抽象, fact:fact#F1
- §构件声明 OPEN — 依据: code:§Ch3. 决策清单
- §Ch3 大纲（设计决策） OPEN — 依据: code:§Ch3. 决策清单
- §3.1 OK — 对照 fact:fact#F1, fact:fact#F4
- §3.2 OPEN — 依据: code:§Ch2. 四条不变量
- §3.3 OK — 对照 code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — 对照 code:§Ch1. 核心抽象, fact:fact#F5
- §3.5 OK — 对照 code:§Ch3. 决策清单, fact:fact#F3
- §3.6 OK — 对照 code:§Ch3. 决策清单, fact:fact#F3
- §3.7 OK — 对照 code:§Ch2. 四条不变量
- §3.8 OK — 对照 code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — 对照 code:§Ch4. 衔接声明, fact:fact#F1
- §4.1 OK — 对照 code:§Ch4. 衔接声明, fact:fact#F1
- §4.2 OPEN — 依据: code:§Ch3. 决策清单
- §4.3 OK — 对照 code:§Ch3. 决策清单, fact:fact#F3
- §4.4 OK — 对照 code:§Ch1. 核心抽象, code:§Ch4. 衔接声明
- §4.5 OK — 对照 code:§Ch1. 核心抽象
- §4.6 OK — 对照 code:§Ch1. 核心抽象, fact:fact#F5
- §4.7 OK — 对照 fact:fact#F1, fact:fact#F3, code:§Ch4. 衔接声明
- §4.8 OK — 对照 code:§Ch4. 衔接声明
- §4.9 OK — 对照 code:§Ch4. 衔接声明, fact:fact#F3
- §审查 OK — 对照 code:§Ch3. 决策清单, code:§Ch2. 四条不变量

## Probes
- 前置缺口: §3.2.1 / §4.2 ⑤ 设计 P-9（模块长度裁到最后一个 PT_LOAD 文件末端）无承接；§3.2.1 的 BootStorage 所有权说明未含 UEFI 来源记录例外。
- 最强结构风险: §Ch3 设计决策清单只覆盖 P-1–P-8，P-9 缺失，章末掌握物不完整；因此不判 SOUND（P0/P1 成立）。
- 结构判定: 不成立（P0/P1/P2 阻断）；修后重审。
- 三架构: §3.6 已点明三条生产链与两条直核辅助面“实现各异、语义同一”；§3.3 的 [ARCH] 只覆盖 C/Rust 页对齐，未与 §3.6 的三架构结论串联。
- 回读: §4.1 的跨镜像链（decode→store→validate→resume_boot_pt_alloc→resume_additive→store_kernel_info）与源码顺序一致。
- 未读懂处: §3.3 的“`[ARCH]` 差异只落在页对齐”与设计 Ch1 的 4 GiB 截断注记如何对齐；若 Ch1/Ch2 已覆盖，则此注记可忽略。

SUBAGENT WORK END
