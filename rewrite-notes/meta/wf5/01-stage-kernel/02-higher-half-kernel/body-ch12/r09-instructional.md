<!-- wf5 {"body_sha": "b6ef59323de65c5592c27608aa0fa38b59fc2764e1330918c3e9c10c2c38e90e", "commit": "a0e1fd30e850033ae10da9f1242b319bf84e273c", "dispatch": "ses_wf502highebodych109instrud01e62d74df9", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r09-0202b5d2/artifact/body-ch12-4e7d263f.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r09-0202b5d2/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r09", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §1.1 — 四时刻表前的术语段在一段里定义 `PT_LOAD`、VMA/LMA、`vaddr`/`paddr`、`memsz`、恒等映射、高半、低侧/高侧同义共 8 项并附路线图，读者还没看到表格就要同时记住它们，工作记忆负荷过高。 — 拆成一行一个术语的清单（或移到 §1.0 末尾），表前只留一句总起。 — 依据: outline-ch12:§1.1
- [P3] §2.1 — 关于 `.text` 虚拟地址严格大于 0xF0400000 的推导中间插入了 `.usermapped` 两段的对象来源，打断同一条不等式论证。 — 把那句 usermapped 对象来源移到该段末尾或单独成段。 — 依据: outline-ch12:§2.1
- [P3] §2.2A — §1.1 已声明低侧/高侧与低半/高半同义，本节表格又引入第三套叫法「低一侧/高一侧」（§2.5、§2.6 沿用）。 — 统一回低侧/高侧。 — 依据: outline-ch12:§2.2
- [P3] §2.3 — `call` 位移式 `S − (P + 5)` 里的 5 没有交代，读者无法得知它是 `call` 指令（E8 + 4 字节位移）的长度。 — 在 5 首次出现处加一句括注。 — 依据: outline-ch12:§2.4

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）, outline-ch12:§本质 / 大纲原则
- §1.0 OK — 依据: outline-ch12:§1.0
- §1.1 OPEN — 依据: outline-ch12:§1.1
- §1.2 OK — 依据: outline-ch12:§1.0（J1–J4）
- §1.3 OK — 依据: outline-ch12:§1.0（范围边界）
- §1.4 OK — 依据: outline-ch12:§1.2（小结回收）
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.2, outline-ch12:§2.3
- §2.3 OK — 依据: outline-ch12:§2.4, outline-ch12:§2.7, fact:fact#F2
- §2.4 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — 依据: outline-ch12:§2.8

## Probes
- 概念依赖: §1.1 四时刻 → §1.2 J1–J4 → §2.1 链接双地址 → §2.2 装载 → §2.2A 两段式命名 → §2.3 入口 → §2.4 建表 → §2.5 栈落点 → §2.6 回收；链条基本线性，前向引用都有指路。
- 节序: 链接→装载→命名→入口→映射→栈 合理；§2.3 先于 §2.4/§2.5 只为先给控制流起点，两处前向引用（`k_initial_stktop`、映射与栈落点）已显式标注。
- 未落地前置: §2.4 五步建表 — `pg_load` 写 CR3、`vm_enable_paging` 改 CR0/CR4，而 §1.0 声明的「两样基础」没有控制寄存器；CR3 直到本节末尾的引注才有一句定义。
- 负荷: §2.4 与 §2.2A 是两个峰值；§2.4 靠五步表与 2.4.1 位表分块，§2.2A 靠两套机制表与对象落点表分块，整体可读。
- 构件声明: 小结在 §1.4/§2.6 均存在；失败对照只有各节的局部失败形态、无独立节，符合大纲的「无」声明。
- 三架构: §2.2A「同一形状…分组原则相同」、§2.3「分工相同」、§2.6「两边的语义相同」均点明共同语义，未只并列机制。
- 掌握物: §1.4 回收四时刻与 J1–J4；§2.6 的四时刻表与 J→节索引覆盖「按四时刻说出 C 源位置与不变量落点」。

SUBAGENT WORK END
