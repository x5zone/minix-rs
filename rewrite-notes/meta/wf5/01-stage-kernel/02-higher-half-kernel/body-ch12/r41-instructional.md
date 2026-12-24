<!-- wf5 {"body_sha": "238e0fe89ef6d0e394cfcd9bdf967a7d51052ce51664abb0b49de975536d6e49", "commit": "79bd5faa584eff641cb367ad97c1af64abf4d6ee", "dispatch": "ses_wf502highebodych141instru0d7a62bdac5f", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r41-a4a258cf/artifact/body-ch12-46a311cc.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r41-a4a258cf/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r41", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P1] §2.0 — 正文把入口（§2.3）排在运行期映射（§2.4）之前，与大纲 Ch2「链接→装载→运行期映射→入口（§2.1→§2.2→§2.3→§2.4）」及大纲 §2.3 教学要点「先讲恒等映射，再讲高半映射与开分页次序，最后换栈跳转」相反 — 最小修法：按大纲把映射置于入口之前，或由上游定向重做大纲并同步 §2.0 路线 — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.3
- [P3] §1.1 — 第 30 行先用“VMA 与 LMA 的平移量”，而“平移一致”与 vaddr − paddr 的定义在 §1.2 J1 才给出 — 最小修法：在该句补“（VMA 与 LMA 之差，见 §1.2 J1）”或把 J1 定义前移 — 依据: §1.1, §1.2
- [P3] §2.2 — “字节序内部化”是 internalize 的直译，读者不易看出是“把程序头字段从 ELF 字节序转换成本机字节序” — 最小修法：改为中文惯用说法“转换成本机字节序” — 依据: §2.2, outline-ch12:§2.2
- [P3] §2.3 — “执行视图”只在本段出现一次且以括注定义，后文不再使用，属于悬空术语 — 最小修法：改为“CPU 此刻的取指地址”，或后文沿用该词 — 依据: §2.3
- [P3] §2.5 — 第 566 行以“定义在高半通用 .bss 内”解释 k_initial_stack 不在低半引导物理区间，但 .bss 的 VMA 在高半、LMA 仍在低半，单说 VMA 侧不足以推出不在 bootstrap 区间 — 最小修法：点明 .bss 的 LMA 位于 .unpaged_* 三段之后 — 依据: §2.5, §2.1
- [P3] §2.7 — 大纲主线声明与 §2.7 教学要点都提到 riscv64 只作示意，正文 Ch1–Ch2 完全未出现 riscv64，三架构视角只剩两架构 — 最小修法：在 §2.7 末补一句说明 Minix3 C 树只有 i386/earm 两条路径，riscv64 留待 Rust 设计章示意 — 依据: outline-ch12:§本质 / 大纲原则, outline-ch12:§2.7

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, §1. 概述
- §1.0 OK — outline-ch12:§1.0, §1.0
- §1.1 OK — outline-ch12:§1.1, §1.1
- §1.2 OK — outline-ch12:§1.0, §1.2
- §1.3 OK — outline-ch12:§1.0, §1.3
- §1.4 OK — outline-ch12:§1.2, §1.4
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, §2. C 源码分析
- §2.0 OPEN — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.3
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1, §2.1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4, §2.2
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, fact:fact#F1, §2.2A 两段式布局：unpaged 段与高半段
- §2.3 OK — outline-ch12:§2.4, fact:fact#F2, fact:fact#F3, §2.3
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3, §2.4
- §2.5 OK — outline-ch12:§2.3, fact:fact#F1, fact:fact#F3, §2.5
- §2.7 OK — outline-ch12:§2.7, §2.7
- §2.8 OK — outline-ch12:§2.8, §2.8

## Probes
- 未落地前置: §2.4 — pg_identity 的断言只保证 mem_high_phys 非零，内存图收集与切除先于建表推给 01 篇，本章未给最小回顾。
- 概念依赖: 四时刻→J1–J4→链接/装载/映射/进入；§2.3 的 call 位移依赖 §2.1 的 VMA/LMA 与 §2.4 的建表，§2.5 的栈落点依赖 §2.2A 的 mpx.o 名单，依赖链闭合。
- 章末掌握: §1.4 回收四时刻、J1–J4 与符号值/可访问性；§2.8 表回收四时刻 C 落点并给 J1–J4→节索引，掌握物齐。
- 结构判定: Ch1 为概述→四时刻→J1–J4→范围→小结；Ch2 为链接→装载→两段式布局→入口→建表→栈落点→ARM 对照→小结，节序与大纲冲突已记 P1。
- 三架构: §2.7 写明“两架构语义同一…实现差异见下表”“各异，语义同一”，§2.8 复述“两边的语义相同”，未见只并列机制。
- 回读: 必读 8 份从头读毕（artifact 598 行分两次读全），16 个位置逐一对照上游。
- 可删句: 未发现必须删除的整段；§2.4.1 末尾关于 vm.h 注释复制的说明可留作读者防误读。

SUBAGENT WORK END
