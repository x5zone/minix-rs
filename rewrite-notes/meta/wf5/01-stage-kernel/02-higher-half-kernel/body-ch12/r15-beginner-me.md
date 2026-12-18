<!-- wf5 {"body_sha": "0e6f5073279b1dbbb8d20cae756c988afec0509af40906d9f4a50c36de5d4159", "commit": "6e19841e1f6bdd84f2e887f2a900fcf0d2d49c89", "dispatch": "ses_wf502highebodych115beginnad1fd4d62dd6", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r15-403b875b/artifact/body-ch12-f9e0075e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r15-403b875b/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r15", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.1（「两者只在某个段的虚拟地址恰好是 0xF0400000 时才相等」） — 「两者」指代不明：上一段同时出现了「装载地址 = 虚拟地址 − 0xF0000000」与「装载地址 = 物理基址」两个表达式，读者要回读才能确定比较的是哪两个。 — 把「两者」改写成这两个表达式的名字或原式。 — 依据: outline-ch12:§2.1, fact:fact#F1
- [P3] §2.3（`push $0` 的解码与本节末段） — 前一处把它说成「帧链的终止槽」，后一处又说它不在帧指针链上、两侧回溯器都不读它；我第一遍分不清这个槽到底起什么作用（真正让链终止的是 `%ebp = 0` 的保存槽）。 — 在第一次解码时就写明「源码注释的 Terminate stack 指这个哨兵槽；帧链的实际终止是保存帧指针槽里的 0，此槽不在链上」，并合并末段的重复说明。 — 依据: outline-ch12:§2.3, fact:fact#F3
- [P3] §2.4（`kern_vir_start`/`kern_phys_start`/`kern_kernlen` 那一条） — 一条 bullet 里连着讲静态量来源与取值、为什么不用参数、4MB 向上取整三件事，单行过长，读到后半句时前半句的主线已经丢了。 — 拆成三条 bullet：来源与取值；为什么用文件级变量；4MB 向上取整。 — 依据: outline-ch12:§2.3, fact:fact#F3
- [P2] §2.5（「由此 J2 的第二半成立」） — 结论从「k_initial_stack 在 .bss 内、_end 之前」直接跳到「pg_mapkernel 的映射跨度按 4MB 向上取整并覆盖它」，但映射长度取的是 `_kern_size`；正文没有说明 `_kern_size` 的赋值点在 `.bss` 中相对栈定义的位置，读者无法判断它是否覆盖栈顶。 — 补一句 `_kern_size` 在 `.bss` 的全部输入段之后赋值（或给出 `_kern_size ≥ k_initial_stktop − _kern_vir_base` 的依据），再下覆盖结论。 — 依据: outline-ch12:§2.3, fact:fact#F3

## Verdicts
- §1 OK — 对照 outline-ch12:§1.0、outline-ch12:§1.1：概述只给四时刻模型与 J1–J4，没有越出本章范围。
- §1.0 OK — 对照 outline-ch12:§1.0：导读给出两样前置基础与阅读路线，没有新增承诺。
- §1.1 OK — 对照 outline-ch12:§1.1：四时刻的身份、地址来源与展开位置逐项对应，VMA/LMA 等术语行内定义。
- §1.2 OK — 对照 outline-ch12:§1.0：J1–J4 的定义、可观测判据与破坏后第一现场齐全。
- §1.3 OK — 对照 outline-ch12:§1.0：范围边界（01 篇、03–05 篇、07 篇与 02-stage-vm）与衔接语义交代清楚。
- §1.4 OK — 对照 outline-ch12:§1.2：小结只回收四时刻与 J1–J4，没有引入新事实。
- §2 OK — 对照 outline-ch12:§2.1：章首段是散文，说明 C 源是真值来源与本章任务。
- §2.0 OK — 对照 outline-ch12:§2.1、outline-ch12:§2.2：路线与小节顺序一致，并解释了入口先于映射讲解的理由。
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1：双基址、AT() 与分组边界都落到了源码锚点。
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4：PT_LOAD 筛选、LOADADDR 与 p_paddr 的对账链完整。
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.1、fact:fact#F1：改名名单、两套前缀机制与落点表相互印证。
- §2.3 OK — 对照 outline-ch12:§2.4、fact:fact#F2：入口寄存器、绝对/相对寻址与 J4 成对性都讲清了。
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3：建表五步、位表与次序理由齐全。
- §2.5 OPEN — 依据: outline-ch12:§2.3, fact:fact#F3；栈落点结论的覆盖关系缺 `_kern_size` 位置说明（见 [P2]）。
- §2.7 OK — 对照 outline-ch12:§2.7：两架构入口寄存器、换栈与跳转逐项对照，并点明实现各异、语义同一。
- §2.8 OK — 对照 outline-ch12:§2.8：四时刻汇总表回收 §2.1–§2.5/§2.7，J1–J4 索引齐全。

## Probes
- 未读懂处: §2.5「由此 J2 的第二半成立」——从「在 .bss 内、_end 之前」推不出「_kern_size 覆盖它」，我不知道 _kern_size 的赋值点在哪。
- 回读: §2.3 的 `call` 位移推导（「把补码这笔账拆开」）读了两遍才跟上；公式略去对齐填充，但文中已注明可用 `nm` 复核，可接受。
- 结构判定: Ch2 先讲入口（§2.3）再讲建表（§2.4/§2.5），与 C 的执行顺序相反；§2.0 给出了理由，我读后不迷路。
- 外部知识缺口: §2.2A 的 awk/grep 复算命令对不熟 shell 的读者是额外门槛；三条命令都有预期输出（13、3、2），跳过命令也能读懂结论。

SUBAGENT WORK END
