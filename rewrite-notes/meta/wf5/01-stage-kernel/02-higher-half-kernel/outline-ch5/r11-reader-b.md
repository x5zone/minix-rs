<!-- wf5 {"body_sha": "753dcc616112b1f03f6a32373369277cff8308f54c328a8702fde290c1dee251", "commit": "8a3dc45ece47a59e360d92a1354fb7be30b10184", "dispatch": "ses_wf502higheoutline11readera441a4179037", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r11-ae3f8826/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r11", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §构件声明 OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §Ch5 大纲（测试） OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §5.1 OK — §02-higher-half-kernel — Ch5 大纲, fact:fact#F4
- §5.2 OK — §02-higher-half-kernel — Ch5 大纲, code:§Ch2. 四条不变量
- §5.3 OK — §02-higher-half-kernel — Ch5 大纲, code:§Ch4. 衔接声明
- §5.4 RESOLVED — F-30b9807f5322 — "进入次序只有代码审查与链尾真机路标"

## Probes
- 盲重建: 只按本质与知识点清单（宿主单测、布局契约 L0–L10、真机门链、机制到证据的反向核对）重建，得到 §5.1 → §5.2 → §5.3 → §5.4，与实际节序一致。
- 依赖边: §5.2 → §5.4（J2 行引用的 L5/L7/L9/L10 都先在 §5.2 定义）；同向还有 §5.1 → §5.4（宿主测试）与 §5.3 → §5.4（真机 SP/PC/FP 路标）。
- 盲重建分歧: 无新增分歧（坐标 §5.4）；J1–J4 对照表在重建中同样落在最后一节，未发现新的依赖倒置。
- 读者问句 §5.1: 读到这里我以为已经知道哪一步只由真机链证明，但真机链要到 §5.3 才展开；§5.1 的边界只登记「宿主不覆盖」，不是节序缺陷。
- 读者问句 §5.2: 读到这里我以为已经知道 L0–L10 的证据行，但汇总表在本节、证据行要到 §5.4；本节明说这一分工，汇总在前、证据在后，不构成倒置。
- 读者问句 §5.3: 读到这里我以为已经知道 J3 的映射步骤由哪些宿主断言钉住，但完整汇总要到 §5.4 的 J3 行；§5.3 边界已点名两个测试，属先给事实后汇总。
- 读者问句 §5.4: 读到这里我以为已经知道 M1–M13 的具体行，但本节写「具体行见正文 §5.4」；大纲层面给的是编号约定与覆盖项，具体行由正文承载，不算倒置。
- 越界: 无；§5.1–§5.4 都在本篇「内核镜像：布局、映射与进入高半」的测试与证据范围内，未展开其他章正文或他篇内容。
- 最强结构风险: §5.3 的 J3「进入次序」只有链尾真机路标与代码审查、没有独立断言；大纲在 §5.3 边界与 §5.4 J3 行都登记了这一点，属已知证据边界而非未登记缺口，故仍判 SOUND。
- 结构判定: SOUND（节序与盲重建一致，构件声明四项均成立，无越界项）。

SUBAGENT WORK END
