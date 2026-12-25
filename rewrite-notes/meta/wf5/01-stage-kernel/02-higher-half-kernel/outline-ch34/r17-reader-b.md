<!-- wf5 {"body_sha": "8b113bab903e5ffa7f07b0ceb093f8626facd42b8ec1c733654081672cffdd5d", "commit": "2e107850657ce9e30186f0fffa655c67ee466610", "dispatch": "ses_wf502higheoutline17reader27db4867a3e9", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch34/r17-cce0007e/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r17", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch34", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-higher-half-kernel — Ch3&&Ch4 大纲 OK — 对照 §本质 / 大纲原则, code:§Ch1. 核心抽象, code:§Ch2. 四条不变量, code:§Ch3. 决策清单, code:§Ch4. 衔接声明, fact:pre
- §本质 / 大纲原则 OK — 对照 code:§Ch2. 四条不变量, code:§Ch3. 决策清单, fact:fact#F1, fact:fact#F3
- §构件声明 OK — 对照 §本质 / 大纲原则, code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §Ch3 大纲（Rust 设计决策） OK — 对照 code:§Ch3. 决策清单, fact:fact#F1, fact:fact#F4
- §3.1 OK — 对照 §本质 / 大纲原则, code:§Ch3. 决策清单, fact:fact#F1
- §3.2 OK — 对照 code:§Ch3. 决策清单, fact:fact#F4
- §3.3 OK — 对照 §本质 / 大纲原则, code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.4 OK — 对照 §本质 / 大纲原则, code:§Ch3. 决策清单
- §3.5 OK — 对照 §本质 / 大纲原则, code:§Ch2. 四条不变量, code:§Ch3. 决策清单, fact:fact#F1
- §3.6/3.7/3.8 映射与跳转契约 RESOLVED — F-ba273cfa4c79 — "跨镜像续游标、不重发页，单一 `init` 会断游标）；M-11 Step 1 窗口与 PDE 标志 [ARCH: boot 最小恒等窗口；跨镜像通路不再铺低 4 GiB] [ARCH: Step 1 supervisor-only、仅设备窗口 DEVICE；不继承 C 的 USER/PWT/PCD]（C 的全铺 + USER/PWT/PCD 为否决备选：掩盖野访问且无收益）"
- §Ch4 大纲（实现详解） OK — 对照 §本质 / 大纲原则, code:§Ch4. 衔接声明, fact:fact#F3
- §4.1/4.2 脚本落地与 ELF 摆放 OK — 对照 code:§Ch3. 决策清单, code:§Ch4. 衔接声明, fact:fact#F1, fact:fact#F4
- §4.3/4.4 建根与成对跳转 OK — 对照 code:§Ch3. 决策清单, code:§Ch4. 衔接声明, fact:fact#F3
- §4.5/4.6 完整路径与 C 对照 OK — 对照 §本质 / 大纲原则, code:§Ch4. 衔接声明, fact:fact#F3

## Probes
- 盲重建: 由本质的 J1–J4 与知识点清单重建为「链接布局与栈顶派生（J1/J2）→大页能力→跨距收口→映射与跳转契约（J3/J4）→脚本与 ELF 落地→建根与换栈跳转→完整路径与 C 对照」，与 §3.1–§4.6 的实际节序一致。
- 依赖边: §3.1 → §4.1（AT() 算式与装载摆放）、§3.5 → §4.1（跨距收口用于符号对账）、§3.6/3.7/3.8 → §4.3/4.4（J3/J4 契约落到建根与换栈跳转）、§4.3/4.4 → §4.5/4.6（完整路径回收三架构控制流），均为前向依赖。
- 读者问句: 逐节核对，§3.1 的 AT() 算式留到 §4.1、§3.2 的 PT_LOAD 遍历留到 §4.2、§3.6/3.7/3.8 的 J3/J4 顺序与失败留给 §4.3/4.4，均以显式指路预告，读当前节无需提前掌握后节内容。
- 读者问句: §3.3 先提跨距不 2 MiB 对齐触发 `NoKernelPageSize` 并注明「§3.5 展开」，§3.5 给出定义、ASSERT 兜底与失败形态，依赖顺序成立。
- 越界: 未发现大纲写入契约禁止的内容；§4.3/4.4 只在 resume 路径的步骤里提一句补 Direct Map，未展开其机制，符合 fact:fact#F3 的边界。
- 最强结构风险: §3.6/3.7/3.8 把自举根、五步映射与换栈跳转收在一节，可能挤压 J3/J4 的失败形态，但本节「学会什么」已分别给出「开分页后取指 fault」与「返回地址留旧栈或 SP 落低半」，三架构差异明确交给 §4.3/4.4，结构仍成立。
- 结构判定: 全篇按「Ch3 设计决策 → Ch4 实现详解 → 完整路径与 C 对照」推进，无依赖倒置，J1–J4 在 §本质 / 大纲原则 中声明的落点均可在正文对应节找到。
- 修复核验: §3.6/3.7/3.8 的 M-10 与 M-11 已分别补上「跨镜像续游标、不重发页，单一 `init` 会断游标」与「否决备选：掩盖野访问且无收益」的理由，原 F-ba273cfa4c79 已消解。

SUBAGENT WORK END
