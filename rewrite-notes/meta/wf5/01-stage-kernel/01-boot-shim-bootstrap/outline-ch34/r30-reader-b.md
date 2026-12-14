<!-- wf5 {"body_sha": "5431594d26ba622f84ea509625b3baf081ca5c592c0439df30c63122b883b085", "commit": "f55cde661d35327131f1d2ab1a7683a73a1f505b", "dispatch": "ses_wf501bootoutline30reader442df51f83ab", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r30-d9d1d41d/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r30", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §3.3 — 首句用“直核辅助面”讲按通路占用，但 3+2 路径分组到 §3.6 才定义，读者需回看才能确定所指。 — 在 §3.3 首句补“（路径分组见 §3.6）”，或把 §3.6 的分组前移到 §3.3 之前。 — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲
- [P3] §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 — 节标题与正文用“失败覆盖”，与构件声明“失败对照=无”字面冲突，需一整段解释才能区分。 — 改为“验证覆盖”并同步表头与正文，删去解释句。 — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §Ch3 大纲（设计决策）, §Ch4 大纲（实现）
- §构件声明 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §Ch3 大纲（设计决策）, §Ch4 大纲（实现）
- §Ch3 大纲（设计决策） OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch3. 决策清单
- §3.1 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则, fact:fact#F4
- §3.2 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch3. 决策清单, fact:fact#F1
- §3.3 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §3.5 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch3. 决策清单
- §3.6 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch3. 决策清单, fact:fact#F3
- §3.7 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量
- §3.8 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量, §3.2
- §Ch4 大纲（实现） OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明
- §4.1 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明, §3.6
- §4.2 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明, §3.6
- §4.3 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明, §3.8
- §4.4 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch1. 核心抽象, fact:fact#F1
- §4.5 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §4.6 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量, §3.4
- §4.7 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明, fact:fact#F1, fact:fact#F2, fact:fact#F3
- §4.8 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明
- §4.9 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明, fact:fact#F3
- §审查 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则

## Probes
- 盲重建Ch3: 语义边界与路径全景 → 四条设计不变量与四类型 → 字段台账与参数表 → 两张内存表与来源/权威 → bump 换手 → 取件抽象 → 门链 → 失败对照。
- 盲重建Ch4: 入口与调用链 → UEFI 九动作 → 取件/装载 → 直核准备与验证覆盖 → 接收构造 → 六个落地区 → arena 换手 → C 对照 → DM 边界 → 归属收束。
- 依赖边: Ch3.2 → Ch3.7（D-I1–D-I4 与所有权先于门链）；Ch3.6 → Ch4.1（3+2 分组先于发送侧表）。
- 节序对比: §3.3 实际位置在 §3.6 之前；依赖图要求路径分组先于按通路展开；分叉后果是读者需回看 §3.6（已作 P3 指路）。
- 盲重建分歧: §3.3 / §3.6 — 我重建的路径全景紧接 §3.1，大纲把 3+2 分组放在 §3.6；分歧只在顺序，不在内容。
- 读者问句: §3.1 无；§3.2 无（authority/门链均带指路）；§3.3 问路径分组 → §3.6；§3.4–§3.8 无；§4.1 问 §4.4/§4.6/§4.8 → 均带指路；§4.2 问模块裁剪 → §4.3 带指路；§4.3A 问接收后续/DM → §4.4/§4.8 带指路；§4.4–§4.9 无。
- 越界: 无。§4.8 只作 02 概念入口并明说映射归 02；§4.3A 的“失败覆盖”是验证手段，不是不变量失败对照；§4.7/§4.9 的 02/03 提及均为边界声明。
- 结构判定: 最强结构风险是 §3.3 在 §3.6 之前使用 3+2 路径标签；结构仍成立，因为 §3.1 已给出三类引导面并明指 §3.6，§3.3 的按通路规则不要求读者先掌握细分。
- 回读: §3.2.1 的字段台账以示例为主，boot_procs/image 的退场由 Ch1&&Ch2 的 ML-1 承担，本章不重复。
- 可删句: §4.3A 解释“失败覆盖≠失败对照”的长句可在改名为“验证覆盖”后删去。

SUBAGENT WORK END
