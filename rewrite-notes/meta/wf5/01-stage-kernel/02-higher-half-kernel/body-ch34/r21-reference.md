<!-- wf5 {"body_sha": "ae4923e0689a924b9903f956cb7a2c37bc3c13e7da690d3a7d32e4762bdd6249", "commit": "cbf93f4bdae32e44c3b56a0e5d7e074fda0f8fbf", "dispatch": "ses_wf502highebodych321refere7b3cfc8b9ac2", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r21-069e4b01/artifact/body-ch34-b0bcf02c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r21-069e4b01/reference.prompt.md": 1.0}, "role": "reference", "round": "r21", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch34", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "d51b44baf4ec4d7d20b22545bdbe77a6f05cf17ca57b76d077483786ea03000b"}} -->
## Findings
- [P3] §4.5 — 「aarch64 退回内联的对照在 01 篇的 3.6 节」中的「退回内联」全章仅此一处、无定义，且 01 篇 §3.6 只列五条路径与直核落位，没有这份对照，按指针跳读落空 — 删去「；aarch64 退回内联的对照在 01 篇的 3.6 节」这半句（§4.4 已有内联测试载体的说明） — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, code:§Ch4. 衔接声明
- [P3] §3.0 — 缩写速查表未收 `AT()`，而 §3.1/§4.1/§4.6 反复使用它且大纲 Ch4 术语候选点名它，章首速查表与 Ch4 术语都查不到 — 在 §3.0 缩写表补一行「`AT()` | 链接脚本给输出段指定 LMA 的表达式（`AT(ADDR(sec) - 基址)`） | §3.1/§4.1」 — 依据: outline-ch34:§构件声明, outline-ch34:§3.1

## Verdicts
- §3 OK — 依据: outline-ch34:§构件声明, outline-ch34:§本质 / 大纲原则, code:§Ch1. 核心抽象, fact:pre
- §3.0 OK — 依据: outline-ch34:§构件声明, outline-ch34:§本质 / 大纲原则, code:§Ch1. 核心抽象, fact:pre
- §3.1 OK — 依据: outline-ch34:§3.1, code:§Ch3. 决策清单, fact:fact#F1, code:§Ch2. 四条不变量
- §3.2 OK — 依据: outline-ch34:§3.2, code:§Ch3. 决策清单, fact:fact#F4
- §3.3 OK — 依据: outline-ch34:§3.3, code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- §3.4 OK — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — 依据: outline-ch34:§3.5, code:§Ch3. 决策清单, code:§Ch2. 四条不变量, fact:fact#F1
- §3.6 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量, code:§Ch3. 决策清单, fact:fact#F3
- §3.7 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单, fact:fact#F3
- §3.8 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单, fact:fact#F3
- §失败现场： OK — 依据: outline-ch34:§构件声明, outline-ch34:§3.1, code:§Ch3. 决策清单
- §小结 OK — 依据: outline-ch34:§构件声明, outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单
- §术语 OK — 依据: outline-ch34:§构件声明, outline-ch34:§本质 / 大纲原则, code:§Ch1. 核心抽象
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）, outline-ch34:§4.5/4.6 完整路径与 C 对照, code:§Ch4. 衔接声明
- §4.0 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）, outline-ch34:§4.5/4.6 完整路径与 C 对照, code:§Ch4. 衔接声明
- §4.1 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1, code:§Ch3. 决策清单
- §4.2 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4, code:§Ch3. 决策清单
- §4.3 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转, outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量, fact:fact#F3
- §4.4 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量, code:§Ch3. 决策清单, fact:fact#F3
- §4.5 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch4. 衔接声明, fact:fact#F3
- §4.6 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §小结 OK — 依据: outline-ch34:§构件声明, outline-ch34:§4.5/4.6 完整路径与 C 对照, code:§Ch4. 衔接声明
- §术语 OK — 依据: outline-ch34:§构件声明, outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明

## Probes
- 缺数字: §4.1/§4.5.1 只列 x86_64 与 riscv64 的基址常量数值，aarch64 的 KERNEL_VIRT_BASE 数值在 Ch3–Ch4 内无落点（§6.2 才出现），按值核对三架构要跳源码。
- 回读: §4.5 状态表的「测试载体」行要回读 §4.5.1 的 riscv64 产物表，才能分清 VMA=LMA 平铺与低装高进两类载体。
- 结构判定: §3.0 缩写表与 Ch3/Ch4 章末术语覆盖多数速查项，但 `AT()` 与 Step 1–4 编号仍要回 §3.1/§3.6 查。

SUBAGENT WORK END
