<!-- wf5 {"body_sha": "1af2755e83cb6700c9a90a2e240e21bfe21ea7d1bf44d7a07dd384fb0f5c930a", "commit": "e5b45428c93b1e34ab784ec3b936578ae911009e", "dispatch": "ses_wf502higheoutline08instru52536d9522df", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r08-ca68a371/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r08", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §本质 / 大纲原则 — 同一层证据在全文有三个名字：第 3 行「布局断言 L0–L10」、本节「布局对账脚本」、构件声明与 §5.2 标题「布局契约 L0–L10」，读者会以为是三种不同的证据。 — 最小修法：以构件声明选定的「布局契约 L0–L10」为准，把另两处改成同名。 — 依据: §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- [P3] §5.4 — 「机制表」在 M1–M13 的编号声明之前出现（「L5/L7/L9/L10 与机制表中的收口/布局断言行」），读者第一遍读到时不知道指哪张表。 — 最小修法：首次出现写成「机制表（M1–M13 行）」，或把编号声明移到该句之前。 — 依据: §5.4, §02-higher-half-kernel — Ch5 大纲
- [P3] §5.2 — 边界句「L0–L10 的汇总表与对应证据行见正文 §5.2 与 §5.4 的反向核对表」在本节里自称「正文 §5.2」，且没有说清哪张表在哪一节。 — 最小修法：写成「L0–L10 汇总表在本节，证据行见 §5.4 的反向核对表」。 — 依据: §5.2, §5.4

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — 对照 code:§Ch1. 核心抽象、code:§Ch2. 四条不变量、fact:pre
- §本质 / 大纲原则 OK — 对照 code:§Ch2. 四条不变量、fact:fact#F1
- §构件声明 OK — 对照 §本质 / 大纲原则、code:§Ch4. 衔接声明
- §Ch5 大纲（测试） OK — 对照 §5.1、§5.2、§5.3、§5.4
- §5.1 OK — 对照 code:§Ch2. 四条不变量、fact:fact#F4
- §5.2 OK — 对照 code:§Ch2. 四条不变量、code:§Ch4. 衔接声明、fact:fact#F1
- §5.3 OK — 对照 code:§Ch2. 四条不变量、code:§Ch4. 衔接声明、fact:fact#F2
- §5.4 OK — 对照 code:§Ch2. 四条不变量、code:§Ch3. 决策清单、fact:fact#F3

## Probes
- 前置缺口: §5.1 的「这条单测失败时哪条不变量被破坏」要用 J1–J4，而本大纲到 §5.4 才展开 J 编号；若 Ch1–Ch4 未给 J 表，§5.1 需补一句回指。
- 结构判定: 最强结构风险是 §5.4 要汇总 §5.1–§5.3 的全部证据名词而自身只给四列表头与一行示例；仍成立，因为依赖边只有 §5.1→§5.4、§5.2→§5.4、§5.3→§5.4，且 §5.2 的 L0–L10 清单与 §5.3 的入口面判据已各自闭合，§5.4 不引入新概念。

SUBAGENT WORK END
