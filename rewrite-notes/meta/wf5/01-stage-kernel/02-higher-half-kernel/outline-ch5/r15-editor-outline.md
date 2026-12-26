<!-- wf5 {"body_sha": "4876ef525e4d4a016bb25071f5bf3538894c2de39134a945c7b13796ef66ac0f", "commit": "fd74a56424840d80af4c7549548f9bf155fd19f9", "dispatch": "ses_wf502higheoutline15editor98a66654d992", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r15-8d73f074/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r15", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch5", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §5.4 — 讲什么写「具体行见正文 §5.4」，在大纲的 §5.4 内把读者指向尚未存在的正文同名节，属于落空的自指指路 — 最小修法：删去「具体行见正文 §5.4」这半句，或改为在本节直接说明机制行由本节对照表给出 — 依据: §5.4, §本质 / 大纲原则
- [P3] §5.4 — 讲什么规定对照表四列表头为「机制（正文位置）」「需要证明什么（可观测断言）」「覆盖状态」「现有证据」，不含「测试」字样，正文照此建表会在 Ch5 测试主张机械门的表头检查处被拒 — 最小修法：把表头写成含「机制」「测试函数」「断言」的列（如「机制 | 测试函数 | 断言 | 覆盖状态 | 现有证据」），或注明「现有证据」列头保留测试函数列 — 依据: §Ch5 大纲（测试）, §5.4

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — 依据: §本质 / 大纲原则, code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §本质 / 大纲原则 OK — 依据: §Ch5 大纲（测试）, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §构件声明 OK — 依据: §本质 / 大纲原则, §Ch5 大纲（测试）
- §Ch5 大纲（测试） OK — 依据: §5.1, §5.2, §5.3, §5.4
- §5.1 OK — 依据: §Ch5 大纲（测试）, code:§Ch2. 四条不变量, fact:fact#F4
- §5.2 OK — 依据: §本质 / 大纲原则, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §5.3 OK — 依据: §本质 / 大纲原则, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §5.4 OK — 依据: §本质 / 大纲原则, code:§Ch2. 四条不变量, fact:fact#F1, fact:fact#F4

## Probes
- 结构冗余: §5.4 讲什么与 §5.2 边界都出现 CI 门链口径，前者服务反查表的证据行、后者服务清单执行边界，是引用而非重复讲解。
- 最强结构风险: §5.2 的 L0–L10 清单与 §5.4 的 J1–J4 反查共用同一批断言，若正文不区分清单定义与反查视角会重复；大纲已用唯一权威清单与证据行两句分工，故仍成立。
- 教学要点可执行性: §5.1 的砍装载族反例、§5.2 的具体失败串、§5.3 的 PC 判据反例与 §5.4 的逐行核对都能直接指导正文写法。
- 参考手册退化: §5.1 至 §5.3 的讲什么条目偏多，但每节都有学会什么与教学要点回答为何需要，未退化为纯条目罗列。
- 构件声明文风: §构件声明 的章首第一句是一句散文，小结给出可核对理由，术语候选四项各带缘由，失败对照为非 Ch3 的「无」。
- 锚点核查: §5.1、§5.2、§5.4 的测试锚点都能解析到带 #[test] 的函数，§5.3 的入口锚点解析到三份测试内核与 kmain_verify。
- 三架构对照: §本质与 §5.3 均点明语义同一、表达式因架构而异，并限定 L10 只属 x86_64。
- 读回执: 必读清单八份文件均已从头读至结尾，包括任务说明、brief、三份规则、大纲、design 与 fact。

SUBAGENT WORK END
