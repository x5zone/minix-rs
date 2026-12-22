<!-- wf5 {"body_sha": "595bbf5ec91c9984f9d39ac093d1fb1d9494ec166710b09f4e8b57f125a14f4b", "commit": "377829d9fe02095317222568013bcfe089d2baec", "dispatch": "ses_wf502higheoutline05instru28cf1f51e9c4", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r05-24123a2a/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r05", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — §本质 / 大纲原则, §构件声明
- §本质 / 大纲原则 OK — §02-higher-half-kernel — Ch5 大纲, code:§Ch2. 四条不变量
- §构件声明 OK — §本质 / 大纲原则, §02-higher-half-kernel — Ch5 大纲
- §Ch5 大纲（测试） OK — §本质 / 大纲原则, code:§Ch4. 衔接声明
- §5.1 OK — fact:fact#F4, code:§Ch2. 四条不变量
- §5.2 OK — code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §5.3 OK — fact:fact#F3, code:§Ch2. 四条不变量
- §5.4 OK — code:§Ch2. 四条不变量, fact:fact#F1

## Probes
- 前置缺口: §5.3 的 delta 补偿来自 riscv64 跳转的前章内容，本节用它解释 pc_at_high 失败却未回指；读者需要记得 delta 是 direct/resume 两条路径的视图差值。
- 结构判定: 最强结构风险是 §5.4 要求读者同时维持 J1–J4、M1–M13 与 §5.2 的 L0–L10 三套编号；仍成立，因为 §5.4 当场声明 M 编号与设计章 M-1–M11 不同源，且每处 M 引用都带一句机制说明，依赖边 §5.1→§5.2→§5.3→§5.4 单调无回跳。
- 回读: §5.2 的 L0–L10 单段清单要回读一次才能把 L3a/b/c 与 L6a/b/c 配回父项；正文按表呈现即可消化，大纲阶段不构成依赖倒置。
- 可删句: 无（各节有独立职责，未发现同义重复到可整句删除）。

SUBAGENT WORK END
