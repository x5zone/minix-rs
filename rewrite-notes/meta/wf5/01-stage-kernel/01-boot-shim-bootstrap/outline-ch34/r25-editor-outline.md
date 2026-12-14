<!-- wf5 {"body_sha": "8b52722d3e3986e74e8ba216fa449f1047b341c3616cf350bcf4855fa9a7609a", "commit": "ac03235c9ad666b919870ee1d99c828a846dd585", "dispatch": "ses_wf501bootoutline25editor93717bd1db8b", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r25-6652074b/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r25", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §3.2 — 第二个子节「参数表语义规约化」挂在 §3.2「按值交接与字段台账」名下，读者在类型与字段台账之后会突然撞到参数表规约，节题没有预告这一块。 — 最小修法：把 §3.2 改名为「交接载体、字段台账与参数表」，或把参数表规约提升为独立一节并更新引用。 — 依据: §3.2, §本质 / 大纲原则
- [P2] §3.3 — 一节同时承载 P-2/P-3/P-4/P-6-B 四个决策与六个学会目标（两张表、来源记录、覆盖审计、reg 长度拒绝、authority 取值、地址域 tag 1），「讲什么」没有分段，「教学要点」把四个教学动作挤在一句，正文会难以分出「表语义」与「来源/权威」两条主线。 — 最小修法：在 §3.3 内明确三段结构（两张表与占用语义 / 来源记录与覆盖审计 / RAM 权威与地址域），或拆出 §3.3A 专讲来源记录与权威、保持后续引用前缀不变。 — 依据: §本质 / 大纲原则, code:§Ch2. 四条不变量
- [P2] §Ch4 大纲（实现） — 章首表五条路径「结束 / 异常」列的终点不一致：UEFI 两行止于 `jump_kernel_image_v1` 入镜像，U-Boot shim 行到 `kmain`，两条直核行也到 `kmain`，且跨镜像接收侧只写在 U-Boot 行，读者无法横向比较五条路径。 — 最小修法：统一终点（五行都写到 `kmain`，或都止于 01/02 边界并另列一行「跨镜像接收侧共同尾」），UEFI 行补上与 U-Boot 行相同的接收侧说明或统一省略。 — 依据: §4.1, code:§Ch4. 衔接声明
- [P3] §4.3A — 节名与表头用「失败覆盖」，而 Ch4 构件声明的「失败对照」列写「无（失败对照只在 Ch3 设计章）」；正文虽解释「验证覆盖≠不变量对照」，字面上仍与模板「失败对照只允许 Ch3」冲突。 — 最小修法：把节名与表头改成「halt 臂验证覆盖」，并在表前一句逐行回指 §3.8 的不变量编号。 — 依据: §4.3A, §3.8
- [P3] §4.6 — §4.6 与 §3.4 的锚点集合完全相同（init/resume、`BUMP_NEXT`、`enter_kernel_image_v1`、`patch_runtime_fields_in`），两节又各列一遍 `root_page`/`bump_base`/`bump_next`/`bump_end` 四个 wire 标量，同一换手机制讲两遍。 — 最小修法：§3.4 只留所有权论证与「机制对象不进 wire、标量进 wire」的结论，四个标量名与 patch 调用统一归 §4.6，§4.6 再补一个接收侧读取锚点以显出与 §3.4 的差异。 — 依据: §3.4, code:§Ch1. 核心抽象
- [P3] §4.9 — §4.9 的归属陈述与 §4.7 重复（并自指「具体归属见 §4.7」），两个锚点也只是 §4.4 已出现的两个落盘终点，本节新增信息只有三条内部边界条件。 — 最小修法：§4.9 收敛为「三条内部边界条件 + 小结」，归属判据并入 §4.7，或补 `kmain`/`cstart` 边界锚点让本节自己立得住。 — 依据: §4.7, code:§Ch4. 衔接声明

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 依据: §本质 / 大纲原则, code:§Ch1. 核心抽象
- §本质 / 大纲原则 OK — 依据: code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §构件声明 OK — 依据: §本质 / 大纲原则, code:§Ch3. 决策清单
- §Ch3 大纲（设计决策） OK — 依据: code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- §3.1 OK — 依据: fact:fact#F1, fact:fact#F4
- §3.2 OK — 依据: fact:fact#F1, code:§Ch3. 决策清单
- §3.3 OPEN — 依据: §本质 / 大纲原则, code:§Ch2. 四条不变量
- §3.4 OK — 依据: code:§Ch2. 四条不变量, §4.6
- §3.5 OK — 依据: code:§Ch3. 决策清单, §4.3
- §3.6 OK — 依据: fact:fact#F4, code:§Ch3. 决策清单
- §3.7 OK — 依据: code:§Ch2. 四条不变量, §3.2
- §3.8 OK — 依据: code:§Ch2. 四条不变量, §3.7
- §Ch4 大纲（实现） OPEN — 依据: §4.1, code:§Ch4. 衔接声明
- §4.1 OK — 依据: fact:fact#F3, code:§Ch4. 衔接声明
- §4.2 OK — 依据: code:§Ch4. 衔接声明, §3.7
- §4.3 OK — 依据: code:§Ch3. 决策清单, §3.5
- §4.3A OK — 依据: code:§Ch4. 衔接声明, §3.8
- §4.4 OK — 依据: code:§Ch1. 核心抽象, §3.2
- §4.5 OK — 依据: code:§Ch1. 核心抽象, §4.4
- §4.6 OK — 依据: §3.4, code:§Ch1. 核心抽象
- §4.7 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3
- §4.8 OK — 依据: code:§Ch4. 衔接声明, §4.1
- §4.9 OK — 依据: §4.7, code:§Ch4. 衔接声明
- §审查 OK — 依据: §本质 / 大纲原则, code:§Ch4. 衔接声明

## Probes
- 结构冗余: §3.4 与 §4.6 共用同一组锚点（init/resume、BUMP_NEXT、enter_kernel_image_v1、patch_runtime_fields_in），同一换手机制在两章各讲一遍；建议 §3.4 只留所有权论证，标量清单归 §4.6。
- 最强结构风险: §Ch4 表的五条路径「结束 / 异常」列终点不一（UEFI 止于入镜像，U-Boot 与直核到 kmain）；因 §4.1 已给出完整汇合链，整体结构仍成立，但表本身应按同一终点统一。
- 参考手册化: 未判 H1；Ch4 各节都有「为什么」入口（§4.5 的「为什么必须落地」、§4.6 的所有权回指），符号密度高但不是纯条目罗列。
- 可删句: §3.3 三架构行重复「按通路占用」一句；§4.9 与 §4.7 重复的归属陈述。
- 回读: §3.2 与 §3.3 各读两遍，确认字段台账与来源记录没有互相吞并。

SUBAGENT WORK END
