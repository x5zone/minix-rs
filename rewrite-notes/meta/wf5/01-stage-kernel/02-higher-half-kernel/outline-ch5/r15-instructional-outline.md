<!-- wf5 {"body_sha": "8b2f37b1b56a065917f80c277118cab17213e4189c742f73ed8690d772c009bc", "commit": "fd74a56424840d80af4c7549548f9bf155fd19f9", "dispatch": "ses_wf502higheoutline15instrud23ec826b5c2", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r15-8d73f074/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r15", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch5", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §5.4 — 反向核对表的结构规划与 Ch5 测试主张表的契约脱节：讲什么把表定为「机制（正文位置）→ 需要证明什么（可观测断言）→ 覆盖状态 → 现有证据」四列，没有「测试函数」列，且 §5.2 还要在它之前放 L0–L10 汇总表；而 Ch5 正文的 D-CH5 机械校验会取正文第一张管道表并要求表头同时含「机制」「测试」列，照此大纲写正文会因首表表头不合规报红，读者也无法逐机制落到具体测试函数 — 最小修法：把 §5.4 表头定为「机制 | 测试函数 | 断言 | 覆盖状态 | 现有证据」（测试函数列填 §5.1、§5.2、§5.4 中可解析到 `#[test]` 的测试名），并注明 §5.2 的 L0–L10 汇总表改用非管道表或置于 §5.4 之后，保证 Ch5 正文第一张管道表是测试主张表 — 依据: §Ch5 大纲（测试）, §5.4

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — 依据: §本质 / 大纲原则, §构件声明, §Ch5 大纲（测试）, §5.1, §5.2, §5.3, §5.4
- §本质 / 大纲原则 OK — 依据: §本质 / 大纲原则, §构件声明, §Ch5 大纲（测试）, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §构件声明 OK — 依据: §构件声明, §本质 / 大纲原则, §5.1, §5.4, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §Ch5 大纲（测试） OK — 依据: §Ch5 大纲（测试）, §本质 / 大纲原则, §5.1, §5.2, §5.3, §5.4, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §5.1 OK — 依据: §5.1, §本质 / 大纲原则, fact:fact#F4
- §5.2 OK — 依据: §5.2, §本质 / 大纲原则, fact:fact#F1, fact:fact#F3, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §5.3 OK — 依据: §5.3, §本质 / 大纲原则, fact:fact#F3, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §5.4 OPEN — 依据: §Ch5 大纲（测试）, §5.4

## Probes
- 前置缺口: 无；§5.1→§5.4、§5.2→§5.4、§5.3→§5.4 的概念依赖边均由各节已给证据锚点支撑。
- 最强结构风险: §5.4 的表头与 §5.2 前置表顺序会影响 Ch5 测试主张表的可执行性（已记 [P2]）；其余依赖顺序、章末掌握物与三架构语义同一均成立。
- 三架构对照: §本质 / 大纲原则 已写「三架构语义同一、表达式因架构而异」，§5.2 的 L9/L10 与 §5.3 的三份测试内核分别给出同判与架构差异。

SUBAGENT WORK END
