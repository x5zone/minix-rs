<!-- wf5 {"body_sha": "3e1982fedf6ae37166e40d1d305129f36f0d735b5f869d1674e1f67cc125ea25", "commit": "3c55fb120a77592f286c3996fa7800f8edea0f3e", "dispatch": "ses_wf502highebodych126instru94cd8de28853", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r26-c0f8b4cd/artifact/body-ch12-e808158b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r26-c0f8b4cd/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r26", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.1 — 「设备窗口」在这里命名（「后文称设备窗口」），但本单元（Ch1–Ch2）再没有用过这个名字，读者多背一个无下文的别名。 — 删去这个命名，或在本单元首次真正用到 PWT/PCD 的段落里用回「设备窗口」。 — 依据: outline-ch12:§1.1
- [P3] §2.1 — `minix_ipcvecs_*` 在 LMA 覆盖反例里先用，直到下一段的 usermapped 来源说明才解释它是 IPC 向量对象。 — 首次出现处加半句「（IPC 向量表，来源见下一段）」，或把来源段前移。 — 依据: outline-ch12:§2.1
- [P3] §2.5 — §2.3 留下的「k_initial_stktop 落在哪」到 §2.5 才回收，而 §2.5 同时引入 k_initial_stack 与 k_boot_stack（连同 §2.3 的 load_stack 共三个 4096 字节栈，k_initial_stktop 与 k_boot_stktop 只差一个词）。 — §2.5 开头先回扣 §2.3 的问题，再给三行栈清单（栈名、所在段、使用者）。 — 依据: outline-ch12:§2.3
- [P3] §2.5 — `bootstrap_start/len` 在第 3 段先用，`kinfo.bootstrap_start`/`bootstrap_len` 到第 5 段才出现。 — 首次出现处写成「引导阶段占用的物理区间（`kinfo.bootstrap_start/len`，下文给出）」。 — 依据: outline-ch12:§2.3

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）、fact:fact#F1
- §1.0 OK — 依据: outline-ch12:§1.0
- §1.1 OK — 依据: outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.0、outline-ch12:§1.1
- §1.3 OK — 依据: outline-ch12:§1.0、fact:fact#F3
- §1.4 OK — 依据: outline-ch12:§1.2
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 依据: outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.1、outline-ch12:§2.2、fact:fact#F1
- §2.3 OK — 依据: outline-ch12:§2.4、fact:fact#F2、fact:fact#F3
- §2.4 OK — 依据: outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 依据: outline-ch12:§2.3、fact:fact#F1
- §2.7 OK — 依据: outline-ch12:§2.7
- §2.8 OK — 依据: outline-ch12:§2.8

## Probes
- 未落地前置: §2.3/§2.5 — §2.3 的换栈推理依赖 §2.5 的落点结论，两者隔着整个 §2.4；建议 §2.5 开头回扣。
- 概念依赖: Ch1 四时刻（链接/装载/映射/进入）→ J1–J4；Ch2 程序头与 VMA/LMA → AT()/ADDR() → LOADADDR 掩码 → unpaged 改名名单与两套命名 → 页目录/4MB 大页/PSE → 换栈入口；每个前驱都在使用前出现。
- 掌握物: §1.4 覆盖四时刻、J1–J4 与符号值/可访问性；§2.8 的表格覆盖四时刻的 C 产物与 J1–J4 索引，与大纲的「学会什么」一致。
- 结构判定: 构件声明核对通过：两章小结都在；「失败对照」未以独立构件出现，§2.1/§2.2A.4/§2.3/§2.4 的「会怎样」属大纲允许的局部失败形态。
- 三架构对照: §2.2A.3、§2.3 的 ARM 段、§2.7、§2.8 都有一句共同语义（同一形状/分工相同/语义同一/语义相同），没有只并列机制的段落。
- 节序判定: §2.3 入口先于 §2.4/§2.5 映射有控制流理由，不建议改序；只需 §2.5 回扣。
- 可删句: §2.2A.1 关于 pre_init.c 自行定义 UNPAGED 的括注不服务主线，可删。
- 回读: §2.3 的位移公式段需要回读一次，但结论有位模式算式支撑。

SUBAGENT WORK END
