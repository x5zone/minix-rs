<!-- wf5 {"body_sha": "538e1fe9edcb49bb6df0fe0fc887a5a55d3cb78bc4a21587a186be6adccc351d", "commit": "b9a4b067771be7159f8383d01e9374f965f69882", "dispatch": "ses_wf502highebodych119instrua207c8f88ff9", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r19-51243973/artifact/body-ch12-32d86e6e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r19-51243973/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r19", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.4 — pg_identity 解码把两条「Rust 对照」夹在 C 行为之间（USER 位、缓存位之后），C 叙事被切成三段。 — 把两条 Rust 对照移到 §2.4 末尾合成一段。 — 依据: outline-ch12:§2.3, fact:fact#F3
- [P3] §1.1 — 同一概念用名不一：四时刻在 §1.1 叫「摆放」，§2.0/§2.8 叫「装载/装载摆放」；段大小先写 memsz、§2.1 又写 p_memsz。 — 统一为一个名字（建议「装载」与 p_memsz），首次出现处标注同义写法。 — 依据: outline-ch12:§1.1, outline-ch12:§构件声明
- [P3] §2.7 — §2.5 之后直接是 §2.7，正文没有说明 §2.6 为何缺号，顺序阅读会以为漏了一节。 — 在 §2.7 开头加一句「§2.6 沿用上游编号，本篇无此节」。 — 依据: outline-ch12:§2.7

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1, outline-ch12:§构件声明
- §1.2 OK — outline-ch12:§1.0（J1–J4 的讲什么）
- §1.3 OK — outline-ch12:§1.0（范围边界）
- §1.4 OK — outline-ch12:§1.2（小结）
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2
- §2.3 OK — outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F2
- §2.4 OPEN — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3（换栈目标）, fact:fact#F1
- §2.7 OK — outline-ch12:§2.7
- §2.8 OK — outline-ch12:§2.8

## Probes
- 未落地前置: §2.3 → §2.5：§2.3 的换栈推演以 k_initial_stktop 落在高半 .bss 为前提，而该结论到 §2.5 才给出；§2.3 只用「由 §2.5 判定」指路。
- 新概念: PT_LOAD、VMA/LMA、p_vaddr/p_paddr、J1–J4、位置计数器、AT()、孤儿段、p_filesz/p_memsz、LOADADDR、marks/MARK_DATA、objcopy --prefix-symbols、unpaged_/__k_unpaged_、ENTRY、multiboot_info/MAGIC、kinfo、k_initial_stktop、CR0/CR3/CR4、PSE/PGE/PWT/PCD/WP/PG/PE、pagedir/pde、_kern_size/_end、NOBITS、bootstrap_start/len、LABEL/_C_LABEL、K_STACK_SIZE。
- 依赖图: ELF 程序头 → p_vaddr/p_paddr → AT()/LOADADDR 对账 → 段体落点；kernel.lds 位置计数器 → unpaged 组/高半组 → pg_identity → pg_mapkernel → pg_load → vm_enable_paging → 换栈 → call kmain；改名名单 → unpaged_*.o → mpx.o 例外 → k_initial_stktop 落点 → J2。
- 章末掌握物: §1.4 四条覆盖四时刻、J1–J4、符号值/可访问性；§2.8 四行表回收 §2.1/§2.2/§2.4/§2.3+§2.7 与 J 落点，§2.5 在第 4 行以一句带过；两章均有小结。
- 工作记忆负荷: §2.4 峰值最高（五步 + 三函数 + 两张位表 + 一处注释勘误）；§2.3 同时携带「栈落点待 §2.5」「映射待 §2.4」两个悬置问题，已用指路句缓解。
- 悬空/幽灵概念: 未发现引入后不用的概念；PAE 只在 §2.4 代码注释的省略说明里出现，未展开，非主线。
- 构件判定: 未出现「失败对照」「问题入口」「术语表」「最小示例」标题；两章小结齐全（§1.4/§2.8）。§2.1/§2.3/§2.4/§2.5 的「会怎样」段落是大纲 §2.x 教学要点许可的局部失败形态，不算保留「失败对照」构件功能。
- 三架构判定: §2.7 明写「语义同一」；§2.2A「同一形状/分组原则相同」、§2.3「分工相同」、§2.8「两边语义相同」都点明共同语义，无「堆细节」。
- 节序判定: §2.2A 属链接期话题却排在 §2.2 之后；它同时为 §2.5 的 mpx.o 落点铺垫，当前顺序可读，不必移动。
- 编号对照: 正文与大纲节号有重排（Ch1 新增 §1.2 J1–J4、小结移到 §1.4；Ch2 的 §2.3/§2.4 对调并插入 §2.2A/§2.4.1）。正文内部引用自洽（§1.1/§2.0/§2.8 都按新编号指向），§2.0 已解释入口先于映射；后续单元若按大纲号引用需自行对照。

SUBAGENT WORK END
