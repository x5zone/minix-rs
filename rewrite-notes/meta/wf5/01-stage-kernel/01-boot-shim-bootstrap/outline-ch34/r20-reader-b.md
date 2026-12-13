<!-- wf5 {"body_sha": "ef2d94c6086fee956f47ac154d94abfe51c2160651adfdec18c34442024996fc", "commit": "5317195407667e716a1c81cffe6026d8051273cc", "dispatch": "ses_wf501bootoutline20reader18f8f578d1b0", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r20-89019303/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r20", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 — 覆盖表把「坏表址（unaligned / outside）」记为 QEMU `neg_case` 覆盖，但设计 Ch4 衔接声明只登记三条可合成负例（BootFileTable magic bad、no BootFileTable、module placement failed），两处口径对不上，读者无法判断该行是第四条负例还是与某一条重复。 — 最小修法：把该行并入 `no BootFileTable` 并注明，或改成「代码审阅」，或在行内写明它对应设计里的哪一条负例。 — 依据: §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- [P3] §3.3 两张内存表与来源记录 — 「C 的 32 位端口」没有点名，设计写的是 i386/earm 两个 32 位端口，读者无法确定对照的是哪两条 C 路径。 — 最小修法：改为「C 的 i386/earm 两个 32 位端口」。 — 依据: §3.3 两张内存表与来源记录, code:§Ch1. 核心抽象

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 对照 §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch1. 核心抽象, code:§Ch2. 四条不变量, code:§Ch3. 决策清单, code:§Ch4. 衔接声明, fact:fact#F1
- §本质 / 大纲原则 OK — 对照 §本质 / 大纲原则, code:§Ch1. 核心抽象
- §构件声明 OK — 对照 §构件声明, code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §Ch3 大纲（设计决策） OK — 对照 §Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — 对照 §3.1, code:§Ch4. 衔接声明, fact:fact#F1, fact:fact#F4
- §3.2 OK — 对照 §3.2, code:§Ch1. 核心抽象, code:§Ch3. 决策清单, fact:fact#F1
- §3.3 OK — 对照 §3.3, code:§Ch1. 核心抽象, code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — 对照 §3.4, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §3.5 OK — 对照 §3.5, code:§Ch3. 决策清单
- §3.6 OK — 对照 §3.6, code:§Ch3. 决策清单, fact:fact#F3, fact:fact#F4
- §3.7 OK — 对照 §3.7, code:§Ch2. 四条不变量
- §3.8 OK — 对照 §3.8, code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — 对照 §Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — 对照 §4.1, code:§Ch4. 衔接声明
- §4.2 OK — 对照 §4.2, code:§Ch4. 衔接声明
- §4.3 OK — 对照 §4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OPEN — 依据: §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — 对照 §4.4, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §4.5 OK — 对照 §4.5, code:§Ch2. 四条不变量
- §4.6 OK — 对照 §4.6, code:§Ch4. 衔接声明
- §4.7 OK — 对照 §4.7, code:§Ch4. 衔接声明, fact:fact#F1, fact:fact#F2, fact:fact#F3
- §4.8 OK — 对照 §4.8, code:§Ch4. 衔接声明
- §4.9 OK — 对照 §4.9, code:§Ch4. 衔接声明
- §审查 OK — 对照 §审查, §01-boot-shim-bootstrap — Ch3&&Ch4 大纲

## Probes
- 盲重建: 只给本质与知识点时，我重建的依赖序是协议边界 → 类型分工/字段台账/参数规约 → 内存表与来源 → 分配器换手 → 取件抽象 → 路径 3+2 → 门链 → 失败对照；Ch4 为入口链 → UEFI 动作 → 取件 → 直核准备 → 收发构造 → 落地区 → arena 换手 → C 对照 → DM 概念入口 → 边界。与实际节序一致，唯一分叉是 §3.2 把参数规约收成 3.2.2，我重建时单列；无节序后果。
- 盲重建分歧: 无实质分歧（仅 §3.2 的 3.2.1/3.2.2 合并写法不同）。
- 依赖边: §3.2.1 → §3.8（D-I1–D-I4 先在 3.2.1 定名，3.8 才按名对位）；同向复核 §3.4 → §4.6、§3.6 → §4.1。
- 大纲读者问句: 读 §4.4 时我以为已经知道落地区清单，实际 §4.5 才给；不判缺陷，因为 §4.4 的「学会什么」只要求区分两条接收路径，不需要六个 store 的名字。
- 越界: 未发现把 02/03 机制写进 01 的节；§4.8 明标 DM 归 02，§4.9 明列 02/03 归属。
- 最强结构风险: §4.1/§4.6 先用 establish_boot_dm 与换手，DM 的概念入口在 §4.8；仍成立，因为 §4.1 明说「只在 §4.8 作概念入口」，§4.9 又把 DM 归 02，只点名不展开。
- 结构判定: SOUND；无 H1–H3，§4.3A 一处覆盖口径待对齐（见 Findings 的 P2）。

SUBAGENT WORK END
