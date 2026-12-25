<!-- wf5 {"body_sha": "1d739ed5d524817356dc02a0e6a28093c1e624c8f33c3d88214660354fd8a87e", "commit": "2e107850657ce9e30186f0fffa655c67ee466610", "dispatch": "ses_wf502higheoutline17instrub00b7b6e3f81", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch34/r17-cce0007e/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r17", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch34", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §3.6/3.7/3.8 映射与跳转契约 — 「学会什么」只列 J3/J4，未给同节「讲什么」中 M-10（resume 跨镜像续游标换手）与 M-11（Step 1 窗口范围与 PDE 标志偏离）任何可检查的掌握物或教学要点落地，违反「学会什么须覆盖本节核心概念、章末掌握物明确」的结构原则 — 最小修法：在「学会什么」补两条可检查问法（M-10：说明为何必须用 `resume` 单一入口、单一 `init` 会断游标；M-11：说明 Step 1 只铺登记窗口与 supervisor-only/仅设备窗口 DEVICE 的偏离），并在教学要点点明各自的检查点 — 依据: §3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单
- [P2] §构件声明 — 术语候选未逐条回答「为何需要」：Ch3 的「自举根：开分页前建立的根页表」与 Ch4 的「AT()：装载地址与 VMA 的偏移表达式」「kmain_verify：入口 SP/PC/FP 检查」「C 对照：同一语义在三架构与 C 中的落点」只给定义或同义复述，违反构件声明「术语候选每条都说出为何需要」的判据 — 最小修法：逐条改成「词：为何必须记住」形式（如自举根是 J3 五步的落点、AT() 是读 `.ld` 装载地址的前提、kmain_verify 是入口契约的唯一验证点、C 对照用于核对三架构与 C 的语义同一） — 依据: §构件声明, §本质 / 大纲原则

## Verdicts
- §02-higher-half-kernel — Ch3&&Ch4 大纲 OK — §本质 / 大纲原则, code:§Ch2. 四条不变量
- §本质 / 大纲原则 OK — code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §构件声明 OPEN — 依据: §构件声明, §本质 / 大纲原则
- §Ch3 大纲（Rust 设计决策） OK — code:§Ch3. 决策清单, §本质 / 大纲原则
- §3.1 OK — code:§Ch3. 决策清单, fact:fact#F1
- §3.2 OK — code:§Ch3. 决策清单, fact:fact#F4
- §3.3 OK — code:§Ch3. 决策清单, fact:fact#F1
- §3.4 OK — code:§Ch3. 决策清单
- §3.5 OK — code:§Ch2. 四条不变量, fact:fact#F1
- §3.6/3.7/3.8 映射与跳转契约 OPEN — 依据: code:§Ch3. 决策清单, §本质 / 大纲原则
- §Ch4 大纲（实现详解） OK — code:§Ch4. 衔接声明, fact:fact#F3
- §4.1/4.2 脚本落地与 ELF 摆放 OK — code:§Ch3. 决策清单, fact:fact#F4
- §4.3/4.4 建根与成对跳转 OK — code:§Ch4. 衔接声明, code:§Ch3. 决策清单
- §4.5/4.6 完整路径与 C 对照 OK — code:§Ch4. 衔接声明, fact:fact#F3

## Probes
- 前置缺口: 无（VMA/LMA 在构件声明术语候选给出，J1–J4 按 Ch1/Ch2 冻结约定引用）
- 检查过的最强结构风险: §3.6/3.7/3.8 单节承载 J3 五步、M-10、M-11 与 J4 四组契约，工作记忆负荷最高；但 Step1→Step2→Step2b→Step2c→Step3 的依赖边与 J3/J4 失败形态齐全，M-10/M-11 掌握物缺口已列 Findings，尚不构成 H1
- 结构判定: 全篇按链接布局→ELF 解析→栈顶派生→大页能力→跨距收口→映射与跳转契约推进，后节概念均在前节或 Ch2 已给出，无幽灵概念
- 三架构对照: 顶部「三架构」行与 §4.5/4.6 都明写「实现各异、语义同一」，§4.3/4.4 教学要点要求先讲共同语义再讲架构差异
- 可删句: 暂未发现必须删去的冗余句

SUBAGENT WORK END
