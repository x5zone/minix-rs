<!-- wf5 {"body_sha": "e6865fd7f5f0dcc95fdc522a4aa3e1a8d908242b7896798566ab564a0cad604f", "commit": "6ee44841dd6b17ddbb253fe4115669f5c780aaa3", "dispatch": "ses_wf502highebodych116instruf1ed348b7d19", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r16-d75437d0/artifact/body-ch12-c4dbf0e5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r16-d75437d0/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r16", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.0 — 小节编号从 §2.5 直接跳到 §2.7，正文没有说明 §2.6 为何留空，读者会以为漏了一节。 — 在 §2.0 的路线句后补一句「§2.6 留空；§2.7/§2.8 沿用上游大纲编号」。 依据: outline-ch12:§2.7
- [P3] §2.1 — `.usermapped` 与 `minix_ipcvecs_*` 首次出现只给对象来源和「表」字，没有说明它们是什么。 — 补一句「`.usermapped` 放用户态可读的内核信息结构与 IPC 向量表」。
- [P3] §2.3 — `load_stack` 的括注写「`load_stack` 起、`load_stack_start` 止」，而 `start` 恰是栈顶（设栈取它），命名与括注方向相反，容易读错。 — 改成「`load_stack` 是栈底、`load_stack_start` 是栈顶（设栈取栈顶）」。
- [P3] §2.4 — §2.4.1 的位表把 `I386_VM_ADDR_MASK_4MB` 的含义写成「取 4MB 对齐的物理地址」，与 §2.4 正文「清低 22 位、向下取整」不一致，易读成就近或向上对齐。 — 统一为「清低 22 位（向下取整到 4MB）」。

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§1.0
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.0, outline-ch12:§1.2
- §1.3 OK — outline-ch12:§1.0, outline-ch12:§Ch1 大纲（理论）
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, fact:fact#F1
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F1
- §2.7 OK — outline-ch12:§2.7
- §2.8 OK — outline-ch12:§2.8, fact:fact#F1

## Probes
- 未落地前置: §1.1 的判据列先用 J1–J4，J1–J4 到 §1.2 才定义；原句已写「判据列引用 §1.2」，属可接受的先引用后定义。
- 概念依赖: 四时刻 → VMA/LMA → 符号值/可访问性 → J1–J4 → 位置计数器/AT() → 程序头/LOADADDR → 改名与符号前缀 → 绝对/相对寻址 → 五步建表 → 栈落点 → ARM 对照；依赖单向、无环。
- 引入顺序: 除 §1.1 的 J1–J4 与 §2.3 的 `k_initial_stktop` 两处先引用后定义外，其余新概念都在首次出现处或紧邻小节落地；两处都有显式指路。
- 章末掌握物: §1.4 回收四时刻、J1–J4 与符号值/可访问性；§2.8 按四时刻回收 C 落点并给 J→节映射；对照大纲各节「学会什么」未见未兑现项。
- 工作记忆负荷: Ch2 命名实体约 40 个（段名、符号、函数、位常量）；最重的是 §2.4，已由五步表、三个函数的逐条解码与 §2.4.1 两张位表分摊。
- 悬空概念: `.usermapped`/`minix_ipcvecs_*` 只在 §2.1 出现且无定义（已写 [P3]）；其余新词都有行内定义或指路。
- 节序建议: 保持 §2.1→§2.2→§2.2A→§2.3→§2.4→§2.5→§2.7；§2.3 先于 §2.4 的理由已在 §2.0 写明，不建议再调。
- 构件声明: 两份小结都在；没有独立的「失败对照」节，只有内联「会怎样」反例，大纲 §Ch3 一行允许局部失败形态；术语候选四项都在 Ch1 首次出现处定义。
- 三架构对照: §2.2A 用「同一形状/分组原则相同」、§2.3 用「分工相同」、§2.7 用「语义同一」点明共同语义，未见只并列机制的堆细节。
- 可删句: §2.1 首个反例里的 NOBITS 嵌套括注是本章最长的括注，属候选压缩点；主线不依赖「若 `.bss` 独立成段」那一支。
- 回读: §2.4 的 961 下标推导与 §2.5 的「名字不是判据」两处需要回读前文，正文都给了显式指路。
- 结构判定: 全章按「四时刻 → 不变量 → 范围 → C 源逐段 → 三架构 → 小结」组织，Ch1 理论章、Ch2 样例技术博客的分工成立。

SUBAGENT WORK END
