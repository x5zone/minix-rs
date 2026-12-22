<!-- wf5 {"body_sha": "868808481abd287d669e762913bae441e74fe8a4d9d7bfe29f4ff4fe201808c2", "commit": "ea0745eeb39b3d288ab61294ff6b65cabb6c223f", "dispatch": "ses_wf502highebodych308instruc073aac038e8", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r08-4cc5d22e/artifact/body-ch34-ec21e0d5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r08-4cc5d22e/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r08", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §4.5 — `BootFileTable` 在跨镜像交接一段只出现一次，既没有一句定义也没有跨篇指路，读者不知道它指模块来源的那张表、还是 `opensbi,boot-file-table` 属性本身。 — 首次出现处补半句定义并指到 01 篇对应节（如「（引导文件表，01 篇 §…）」），或换成与属性名对应的描述词。 — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照
- [P3] §4.5 — `medany` 在 §4.4 是代码模型（`-mcmodel=medany`），这里却写成「源码注释把这一实测事实记作 `medany`」，同一个名字同时承担构建选项与执行视图，读者分不清它修饰代码还是描述 CPU 从哪取指。 — 先写现象再注代码模型：如「镜像按物理基址视图执行；代码按 `-mcmodel=medany` 编译，取址是 PC 相对的（§4.4）」。 — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单
- §3.0 OK — outline-ch34:§本质 / 大纲原则, §3
- §3.1 OK — outline-ch34:§3.1, fact:fact#F1
- §3.2 OK — outline-ch34:§3.2, fact:fact#F4
- §3.3 OK — outline-ch34:§3.3, §3.1
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, §3.3
- §3.6 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch4. 衔接声明
- §3.8 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, fact:fact#F3
- §失败现场： OK — outline-ch34:§Ch3 大纲（Rust 设计决策）, fact:fact#F1
- §小结 OK — outline-ch34:§Ch3 大纲（Rust 设计决策）, §3.4
- §术语 OK — outline-ch34:§构件声明, §3.1
- §4 OK — outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.0 OK — outline-ch34:§本质 / 大纲原则, §4
- §4.1 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1
- §4.2 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.4 OK — outline-ch34:§4.3/4.4 建根与成对跳转, §3.7
- §4.5 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照, §4.3
- §4.6 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F3
- §小结 OK — outline-ch34:§Ch4 大纲（实现详解）, §4.5
- §术语 OK — outline-ch34:§构件声明, §4.3

## Probes
- 未落地前置: §4.5 的 `BootFileTable` 与 `medany` 都是一次性名词（前者无定义，后者与 §4.4 的代码模型含义脱节），已记入 Findings 的两条 P3；其余必读节的前置或在本章内落地，或由 §3.0/§4.0 的导读指到上游。
- 结构判定: 构件声明核对通过：Ch3 保留失败对照（各节内联 + 失败现场）、小结与术语；Ch4 只有小结与术语，失败形态统一回指第 3 章，没有以别的名字保留「失败对照」。
- 三架构判据: 逐段核对 §3.1、§3.4、§4.3、§4.4 的三架构对照，都有点明共同语义的句子（§3.1「两种写法保证的是同一条不变量」、§3.4「每个架构必须显式回答自己的页大小能力」、§4.4「三份实现做同一件事，指令不同」；§4.3 的共用 Step 编号与共用 Step 2c 同此），不判「堆细节」。
- 概念依赖: §3.1 链接形态/LMA → §3.2 解析器 → §3.3 栈顶 → §3.4 大页能力 → §3.5 收口与粒度 → §3.6 J3 建根 → §3.7 J4 契约 → §3.8 接收路径；§4 按同一顺序落地（§4.1↔§3.1/§3.5、§4.2↔§3.2、§4.3↔§3.4–§3.6、§4.4↔§3.7、§4.5/§4.6 汇总）。
- 节序建议: 现序与依赖图和大纲一致（§3.1→…→§3.8；§4.1→…→§4.6），不建议调整；§3.3 对 §3.5 的前指有括注承接。

SUBAGENT WORK END
