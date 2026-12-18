<!-- wf5 {"body_sha": "a8fc2c9c049687d6b7ad16dde7ce7498f28aa560cb8235b95245f80b2f52a1f9", "commit": "43829b60159c1dbaa01b1be5b34abd97baa3b62b", "dispatch": "ses_wf502highebodych120beginn376651122ce9", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r20-cf4c045e/artifact/body-ch12-4fce422e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r20-cf4c045e/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r20", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.1 — 第 123 行「`AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)` 这`AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)`」把同一短语写了两遍、中间夹一个孤立的「这」，读到此处必须跳过重复才通。 — 删去「这」及其后的重复片段，只留一份「`AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)`」。 — 依据: outline-ch12:§2.1
- [P3] §2.1 — kernel.lds 节选的注释说「省略号处为段体、别名与 .text 之后的 .data/.bss/_end」，但节选在 `.text` 行结束，`.data/.bss/_end` 既未出现也无省略号标记。 — 注释只写实际省略的内容（段体与别名），或删去「.text 之后的 .data/.bss/_end」。 — 依据: fact:fact#F1
- [P3] §2.2A — 第 153 行标题「改名规则与段落点」里的「段落点」不成词（本节讲的是对象落点），且该小节末条列表与 `#### 2.2A.2` 标题之间缺空行。 — 标题改为「改名规则与对象落点」，并在 §2.2A.2 标题前补一个空行。 — 依据: outline-ch12:§2.2

## Verdicts
- §1 OK — 依据: outline-ch12:§1.0、fact:fact#F1：概述先立四时刻与 J1–J4，术语在首用处行内定义。
- §1.0 OK — 依据: outline-ch12:§1.0：导读的阅读前提与路线同实际小节顺序一致。
- §1.1 OK — 依据: outline-ch12:§1.0、fact:fact#F1、fact:fact#F3：四时刻表与后续展开位置（§2.1/§2.2/§2.4/§2.5/§2.3）对得上，恒等映射/高半/低半均有定义。
- §1.2 OK — 依据: outline-ch12:§1.0、fact:fact#F3：J1–J4 判据与 C 落点（J2→§2.5、J3→§2.4、J4→§2.3）和正文一致。
- §1.3 OK — 依据: outline-ch12:§1.0、fact:pre：范围表把 01/03/04/05/07 篇的归属划清，衔接段给出本篇边界。
- §1.4 OK — 依据: outline-ch12:§1.2：小结只回收四时刻与 J1–J4，不新增事实。
- §2 OK — 依据: fact:fact#F1、fact:fact#F2、fact:fact#F3、fact:fact#F4：章首承接一句，并说明 C 源为真值、区分外部行为与内部实现。
- §2.0 OK — 依据: outline-ch12:§2.1、outline-ch12:§2.2、outline-ch12:§2.3：导读的小节顺序与实际结构一致，并解释了 §2.3 先于映射讲解。
- §2.1 OK — 依据: outline-ch12:§2.1、fact:fact#F1、fact:fact#F2：双基址、`AT()` 与两组平移（unpaged 组为 0、`AT()` 组为 `_kern_offset`）同 kernel.lds 原文一致；两个反例讲清失败形态。
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.2、fact:fact#F4：改名名单、文件名前缀与符号前缀两套机制、对象落点表、mpx.o 不在名单的结论都与 Makefile.inc 一致；ARM32 差异对照点明语义同一。
- §2.3 OK — 依据: outline-ch12:§2.3、outline-ch12:§2.4、fact:fact#F2、fact:fact#F3：head.S 四行、绝对值/相对位移两种寻址、补码回绕与三条推演都讲通；J4 落点明确。
- §2.4 OK — 依据: outline-ch12:§2.3、fact:fact#F3：五步建表与三个函数的解码同源码一致；961 下标、4MB 向上取整、位表与注释错误都对；次序反例说明 J3。
- §2.5 OK — 依据: outline-ch12:§2.3、fact:fact#F3：`k_initial_stack` 在 mpx.S 的 `.bss`，三条证据排除后落到高半；J2 第二半与假设反例成立。
- §2.7 OK — 依据: outline-ch12:§2.7、fact:fact#F2：两架构入口寄存器与换栈跳转逐一对照，并明说指令各异、语义同一。
- §2.8 OK — 依据: outline-ch12:§2.8、fact:fact#F1、fact:fact#F2、fact:fact#F3、fact:fact#F4：小结按四时刻回收，J1–J4 索引与正文一致。
- §2.2 RESOLVED — F-e1a7b6a12df6 — "故 `p_vaddr` 与 `p_paddr` 低 28 位相同"

## Probes
- 未读懂处: §2.1 第 123 行重复句（先跳过重复片段，才还原为「两种写法只在某段虚拟地址恰为 0xF0400000 时相等」）。
- 回读: §2.4「把 `pg_identity()` 排到 `pg_mapkernel()` 之后会怎样」一段数字密集，回读两次才理清 961 号条目的前后值。
- 外部知识缺口: MMIO 只在 §2.1 括注中出现、未展开；其余术语（PT_LOAD、VMA/LMA、CR3、PWT/PCD、TLB、W^X）都在首次出现处有定义。
- 结构判定: 四时刻 → J1–J4 → 逐节 C 源 → ARM 对照 → 小结，路径连续；各节末尾基本都有落点或失败形态，没有断裂。

SUBAGENT WORK END
