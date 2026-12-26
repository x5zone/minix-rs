<!-- wf5 {"body_sha": "304da1db13e515adfd12b56f1b9b08be1ca528ae641f690656808c8fbdd4fd0e", "commit": "fd74a56424840d80af4c7549548f9bf155fd19f9", "dispatch": "ses_wf502higheoutline15readerc6cf8fbf406d", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r15-8d73f074/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r15", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch5", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §5.1 — 「32 位 `PageSize::None` 臂宿主不可达」中的 `PageSize::None` 不是源码符号：设计契约写的是 `PageSize::try_as_usize` 的 `None` 臂，读者按字面找不到该变体 — 最小修法：改为「32 位 `PageSize::try_as_usize` 的 `None` 臂宿主不可达」 — 依据: code:§Ch2. 四条不变量
- [P3] §5.4 — 不可证项同样把 `PageSize::try_as_usize` 的 `None` 臂写成 `PageSize::None`，与设计契约的符号名不符 — 最小修法：改为「32 位 `PageSize::try_as_usize` 的 `None` 臂宿主不可达」 — 依据: code:§Ch2. 四条不变量

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — §本质 / 大纲原则, §构件声明, §Ch5 大纲（测试）, §5.1, §5.2, §5.3, §5.4, code:§Ch2. 四条不变量, fact:fact#F1
- §本质 / 大纲原则 OK — §02-higher-half-kernel — Ch5 大纲, §5.2, §5.3, §5.4, code:§Ch2. 四条不变量, fact:fact#F1
- §构件声明 OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则, §Ch5 大纲（测试）, code:§Ch4. 衔接声明
- §Ch5 大纲（测试） OK — §本质 / 大纲原则, §构件声明, §5.1, §5.2, §5.3, §5.4
- §5.1 OK — fact:fact#F4, fact:fact#F1, code:§Ch2. 四条不变量, §5.4
- §5.2 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明, fact:fact#F1, §5.4
- §5.3 OK — code:§Ch2. 四条不变量, code:§Ch4. 衔接声明, fact:fact#F3, §5.4
- §5.4 OK — code:§Ch2. 四条不变量, code:§Ch4. 衔接声明, §5.1, §5.2, §5.3

## Probes
- 盲重建: 按「三层证据各自能证明与不能证明什么 → §5.1 宿主单测（解析/装载） → §5.2 布局契约 L0–L10 → §5.3 三架构真机门链 → §5.4 J1–J4 机制反查」重建，与 §5.1–§5.4 实际节序一致。
- 盲重建分歧: 无 —— 检验的依赖边为 §5.4 → §5.1/§5.2/§5.3，重建结构与实际节序无分叉。
- 大纲读者问句: §5.1 的「只由真机链证明」其细节在 §5.3，但章首与本质先列了三层证据名，不构成节序阻塞；§5.2 指向 §5.4 的汇总表是查表指引，不需前置阅读。
- 越界检查: 无 —— 各节均在 Ch5 测试证据范围内，未展开 01 篇交接载荷或 07 篇 Direct Map。
- 结构判定: §5.4 反查表同时依赖 §5.1–§5.3 三层证据，是本章最强结构风险；前文已分节给出三层证据与各自边界，依赖边成立。
SUBAGENT WORK END
