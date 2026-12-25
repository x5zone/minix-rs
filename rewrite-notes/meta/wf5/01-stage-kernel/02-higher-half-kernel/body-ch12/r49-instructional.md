<!-- wf5 {"body_sha": "02aa75f7734ce52eb680a91d08ed089ed9549e8f370a0ac287abe5ae91d09645", "commit": "1bf9202721d35c73051aedfd513d01f6dc8d23e5", "dispatch": "ses_wf502highebodych149instrud91f0aa1f4ff", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r49-d1b9fc08/artifact/body-ch12-3d9f0535.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r49-d1b9fc08/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r49", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P2] §2.2 — 导语说 `internalize_phdr` 在逐项筛选之前执行，正文却把它列为「3. 对账」第一项，三步编号与执行顺序相反且同一说明重复两次 — 把「字节序转换（`internalize_phdr`）」提为第 1 步并顺延筛选/读入/对账，或把它移出对账作前置说明 — 依据: outline-ch12:§2.2, fact:fact#F4
- [P2] §2.5 — 夹了两段不服务「`k_initial_stktop` 落在哪一段」判定的旁枝：`.short 0x526F` 魔数段（自述「另一个话题」）与 `bootstrap_start`/`bootstrap_len`+`system_init`+`add_memmap` 回收段，后者越出「到高半 `kmain`」并引入 01 篇的 bootstrap/内存账机制 — 节选去掉 `.data`/`.short` 两行并删魔数段；回收段压成一句带 01/08 篇指针 — 依据: §1.3, outline-ch12:§2.4
- [P2] §2.3 — §2.3.1 表称只列「本篇论证实际用到」的常量，但 `I386_VM_GLOBAL` 行把「用到」写成 `vm_enable_paging`（`pgeok` 置 `CR4.PGE`），该函数并不使用此常量，正文也从未出现该常量的使用点，成为幽灵常量 — 删去该行，或把「用到」改为「§2.3 只讲 `CR4.PGE`；G 位（本常量）未在正文代码节选中出现」并与正文「带 G 位的页表项」对上 — 依据: outline-ch12:§2.3, fact:fact#F3
- [P3] §2.4 — 末段用 `load_stack`/`load_stack_start`、4096 字节、`.data` 说明 01 篇的临时栈，这两个符号在本篇无定义/无锚点，且 §1.3 已把临时栈划归 01 — 改为「低半临时栈（01 篇，`head.S` 的 `load_stack_start`）只供 `pre_init` 期间使用」或补 01 篇指针，删去未落地符号细节 — 依据: §1.3, outline-ch12:§2.4
- [P3] §2.1 — 括注「objcopy 后为 `__k_unpaged_kinfo`」提前使用 objcopy 改名机制，而该机制到 §2.2A.1 才落地 — 改为「（改名后为 `__k_unpaged_kinfo`，机制见 §2.2A）」或把该括注移到 §2.2A — 依据: outline-ch12:§2.1, fact:fact#F1
- [P3] §2.0 — 路线句把 §2.2A 归入「装载」，但 §2.2A 讲构建期改名与对象落段，§2.2 自己也说「段体筛选与符号改名是两件事」 — 把 §2.0 的标签改成「布局与命名」或把 §2.2A 移到 §2.1 之后 — 依据: outline-ch12:§2.1, outline-ch12:§2.2

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, outline-ch12:§本质 / 大纲原则, outline-ch12:§构件声明
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§构件声明
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.0, fact:fact#F3
- §1.3 OK — outline-ch12:§1.0, outline-ch12:§Ch1 大纲（理论）
- §1.4 OK — outline-ch12:§1.2, outline-ch12:§构件声明
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OPEN — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2
- §2.3 OPEN — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.4 OK — outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.5 OPEN — 依据: §1.3, outline-ch12:§2.4
- §2.7 OK — outline-ch12:§2.7, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.8 OK — outline-ch12:§2.8, outline-ch12:§构件声明

## Probes
- 新概念依赖图: §1.1 恒等映射/高半/VMA-LMA/PT_LOAD → §1.2 J1–J4 → §2.1 AT()/LMA → §2.2 LOADADDR → §2.2A unpaged 命名 → §2.3 pg_identity/pg_mapkernel/vm_enable_paging → §2.4 换栈/call 位移 → §2.5 k_initial_stktop 落段 → §2.7 入口对照 → §2.8 回收。
- 引入顺序: 主链按四时刻顺序展开；§2.3 先定义 CR0/CR4/CR3/TLB/W^X 再读代码，§2.4 先给入口约定再拆指令，核心概念均有先行定义或明确指针。
- 章末掌握物: §1.4 回收四时刻/J1–J4/符号值 vs 可访问性；§2.8 用四时刻表与 J1–J4 索引回收 C 落点，兑现大纲 1.2/2.8 的「学会什么」。
- 节序建议: §2.2A 讲构建期改名与对象落段，§2.2 已声明「段体筛选与符号改名是两件事」，§2.0 却把它归入「装载」；可改标为「布局与命名」或移到 §2.1 之后。
- 节序建议: §2.5 属 J2/运行期映射却放在 §2.4 之后，§2.4 对 mov 立即数落点的判定依赖 §2.5；现有指针明确，先见代码再查符号落点可接受。
- 三架构对照: §2.2A.3「结构相同…分组原则相同」、§2.4「两种架构…分工相同」、§2.7「两架构语义同一/各异，语义同一」、§2.8「两边的语义相同」，均点明共同语义。
- 构件声明: 大纲 Ch1/Ch2 失败对照「无」、小结「需要」；正文无失败对照构件（局部失败形态属大纲允许的教学反例），§1.4/§2.8 小结在位，无术语表/最小复算。
- 未落地前置: §2.3 用 add_memmap 解释 assert(cbi->mem_high_phys)，该函数在本篇首次出现且无定义/无 01 篇指针（minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap）。
- 工作记忆: §2.2A.1 的 kmain 定义段与 §2.5 的 LABEL 展开段概念密集，但有表格/步骤承接；§2.2A.3 的 ARM 对象名清单可再压。

SUBAGENT WORK END
