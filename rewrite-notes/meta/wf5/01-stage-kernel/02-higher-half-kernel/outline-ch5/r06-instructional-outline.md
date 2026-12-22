<!-- wf5 {"body_sha": "58e03791c7bb322150f277213b7cc573ff3a902127e57b2361f856499631ce80", "commit": "9df131098b8b7300931aa29c53f25328ea7bce8e", "dispatch": "ses_wf502higheoutline06instru9b2d33562e42", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r06-03a8680d/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r06", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §5.3 真机门链 — 讲什么把路标写成「kernel v0 enter」，而 `os/kernel/src/lib.rs` 里实际的串是 `kernel: v0 enter`（同段的 `step0 validate ok`、`step1+2 mappings ok` 也省略了 `kernel:` 前缀），读者拿大纲去串口日志检索第一条会落空。 — 最小修法：三条路标按源码原文加反引号，至少写成 `kernel: v0 enter`。 — 依据: code:§Ch4. 衔接声明

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §本质 / 大纲原则, §02-higher-half-kernel — Ch5 大纲
- §构件声明 OK — §构件声明, §本质 / 大纲原则
- §Ch5 大纲（测试） OK — §Ch5 大纲（测试）, §5.1, §5.2, §5.3, §5.4
- §5.1 OK — §5.1, fact:fact#F4, code:§Ch1. 核心抽象
- §5.2 OK — §5.2, code:§Ch2. 四条不变量, fact:fact#F1
- §5.3 OK — §5.3, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §5.4 OK — §5.4, code:§Ch2. 四条不变量, code:§Ch3. 决策清单

## Probes
- 前置缺口: §5.3 的 `kern_stack_top`（`sp_exact` 判据）在大纲里没有定义或锚点，只有 §5.4 的 J2 行一句「派生 `kern_stack_top`」；若 Ch2/Ch3 未讲过派生公式，读者只能照抄结论。
- 可删句: 第 3 行与「§本质 / 大纲原则」首句都在说「三层证据 + 标出边界」，留本质一处即可。
- 回读: §5.4 讲什么一段里 M1–M13 与 J1–J4 两套编号交替出现，读到「M7 `p_paddr` 物理写入」时必须回读开头才记得 M 是机制行号；教学要点已用表头 + 示例行缓解。
- 结构判定: 四节按证据层次递进（§5.1 宿主 → §5.2 布局 → §5.3 真机 → §5.4 反向核对），依赖边 §5.2→§5.4、§5.3→§5.4 成立，未发现后节使用未讲概念。
- 最强结构风险: §5.4 一段内同时承载 J1–J4 映射、M1–M13 行号与部分/不可证清单，工作记忆负荷全篇最高；仍成立的理由是正文承诺四列对照表且教学要点要求逐行核对，编号只是行标签、不是新概念。

SUBAGENT WORK END
