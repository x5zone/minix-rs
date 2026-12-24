<!-- wf5 {"body_sha": "181342f927d77dce83244c5c6f701fe3084c1702b52833281e322bfb1198d863", "commit": "a0787e3e7f5baae72924b80bc922070623b1fdb2", "dispatch": "ses_wf502highebodych131instruea3a748bea3f", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r31-1b529851/artifact/body-ch12-1e248517.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r31-1b529851/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r31", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §1.0 — 首次定义页目录写成“存放页表项或大页项的表”，把页目录项与二级页表项混在一起，读者到 §2.4 读到“该条目直接指向 4MB 物理块而不是二级页表”时要回头修正理解 — 改为“页目录：每个条目指向一张页表，或直接指向 4MB 大页物理块”，并把括号内三个概念拆成短句 — 依据: §1, §1.0
- [P2] §1.1 — J4 判据首次出现 SP/PC 却全文未定义，§2.3 又用 EIP 指同一概念，核心不变量的术语门槛没有落地 — 在 §1.1 术语约定补一句“SP/PC 指栈指针/程序计数器，x86 下即 %esp/EIP” — 依据: §1.1, §1.2
- [P3] §2.1 — 末段“两段输入对象……承载 `minix_ipcvecs_*`……以及……的 8 个对象；供 `.usermapped` 的这些对象”指代缠绕，读者分不清哪些对象进 `.usermapped_glo`、哪些进 `.usermapped` — 拆成两句，分别交代两段的输入文件与对象数 — 依据: §2.1, outline-ch12:§2.1
- [P2] §2.2A — §2.2A.2 把 9 个显式对象与三个库清单的 13 个对象名逐个念出（合计 27 个），属穷举清单，读者不必记住文件名也能理解两套命名机制与 `mpx.o` 的落点 — 删去逐项文件名，只保留三个清单名、来源文件与总数 27（或改为短代码节选），代表性对象留在下方落点表 — 依据: §2.2A, outline-ch12:§2.2
- [P3] §2.3 — `push $0` 解码一句里叠用“栈顶哨兵槽/帧指针链/回溯链/%ebp 保存槽”，且“回溯链/帧指针链”此前未定义，读者要跳到 §4.4 才能完全落地 — 压成一句“0 是栈顶哨兵，供回溯定位栈底（细节见 §4.4）” — 依据: §2.3, §1.2

## Verdicts
- §1 OK — §1, §1.0
- §1.0 OPEN — 依据: §1, §1.0
- §1.1 OPEN — 依据: §1.1, §1.2
- §1.2 OK — §1.2, §1.1
- §1.3 OK — §1.3, §1.0
- §1.4 OK — §1.4, §1.2
- §2 OK — §2, §2.0
- §2.0 OK — §2.0, §2.1
- §2.1 OK — §2.1, §2.2
- §2.2 OK — §2.2, outline-ch12:§2.2
- §2.2A 两段式布局：unpaged 段与高半段 OPEN — 依据: §2.2A, outline-ch12:§2.2
- §2.3 OK — §2.3, §2.7
- §2.4 OK — §2.4, §2.3
- §2.5 OK — §2.5, §2.4
- §2.7 OK — §2.7, §2.3
- §2.8 OK — §2.8, §2.7

## Probes
- 未落地前置: §1.1 — J4 用 SP/PC 表述换栈与跳转，但 §1.0 只列 ELF 程序头与分页直觉，未把汇编/寄存器常识列为前置。
- 未读懂处: §2.3 的 `push $0` 哨兵与回溯链说明需要 §4.4 的帧指针链背景才能完全读懂。
- 可删句: §2.2A.2 的 27 个对象逐项清单可压缩为清单名与总数（同 §2.2A finding）。
- 回读: §1.0 的页目录定义与 §2.4 的“条目直接指向 4MB 物理块而不是二级页表”需要对齐。
- 结构判定: Ch1 按四时刻→J1–J4→范围→小结、Ch2 按链接→装载→入口→映射展开；§2.0 已说明入口先于映射的理由，主线可跟随。
- 节序建议: 维持 §2.3 入口先于 §2.4 映射的顺序即可；§2.0 已说明先交代控制流起点，若想严格沿执行序读可把 §2.3 的 pre_init 返回段后移，但非必改。
- 三架构: §2.7 与 §2.8 明说“语义同一/各异”，§2.2A.3 以“同一形状、分组原则相同”收束，未见只并列机制不点共同语义。

SUBAGENT WORK END
