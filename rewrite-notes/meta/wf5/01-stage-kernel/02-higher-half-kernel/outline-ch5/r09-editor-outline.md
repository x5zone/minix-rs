<!-- wf5 {"body_sha": "766755f50f7ed14b00b963cfe02b0f1266eb71fdcd9f8c3e6f73fa9f4d343bc1", "commit": "63d7779389ec18d6dd193530fad76c2ffce86a92", "dispatch": "ses_wf502higheoutline09editor2f0925033939", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r09-d231f08a/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r09", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §5.1 — 学会什么要求「能指出哪一步只由真机链证明」，但本节没有点名那一步，真机链内容又在 §5.3，读者在本节无法核对这条学习结果。最小修法：点名该步（如「进入高半的跳转与 kmain 入口面」），或把这半句移到 §5.3 的学会什么。 — 依据: §02-higher-half-kernel — Ch5 大纲, fact:fact#F4

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §构件声明 OK — §02-higher-half-kernel — Ch5 大纲, §构件声明
- §Ch5 大纲（测试） OK — §02-higher-half-kernel — Ch5 大纲, §Ch5 大纲（测试）
- §5.1 OK — §02-higher-half-kernel — Ch5 大纲, fact:fact#F4
- §5.2 OK — §02-higher-half-kernel — Ch5 大纲, fact:fact#F1, code:§Ch2. 四条不变量
- §5.3 OK — §02-higher-half-kernel — Ch5 大纲, code:§Ch4. 衔接声明, fact:fact#F3
- §5.4 OK — §02-higher-half-kernel — Ch5 大纲, code:§Ch2. 四条不变量, code:§Ch3. 决策清单

## Probes
- 结构冗余: §5.2/§5.4 — 同一门链边界（本地 run_all.sh 不调用 check-layout.sh、由 CI 的 kernel-layout-assertions 作业执行）在两节各写一次；§5.4 可只保留「门链边界见 §5.2」。
- 最强结构风险: §5.4 与 §5.2/§5.3 的证据行重叠（J2 重列 L5/L7/L9/L10，J4 重列 SP/PC/FP）；仍成立，因为 §5.4 是按 J 编号的反向视图，回答「哪个测试能失败、不能证明时缺什么」，与 §5.2 的正向清单、§5.3 的入口面定义掌握目标不同。
- 结构判定: §5.1–§5.3 是三层证据的正向展开，§5.4 是反向核对；四节构成单链，无越界节，主要依赖边为 §5.1/§5.2/§5.3 → §5.4。
- 锚点核对: §5.1–§5.4 的锚点均可定位，其中 8 个唯一锚点解析到 #[test]，满足 C1.8(d)。

SUBAGENT WORK END
