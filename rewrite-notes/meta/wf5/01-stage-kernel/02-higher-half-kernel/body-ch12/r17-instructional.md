<!-- wf5 {"body_sha": "edf13e79fb2b1e3d4e2141fcfbbccf966270765a4bbce25388f327a3aeb3cb6f", "commit": "19fd8154321a16084e65feb109b126acbbb8f044", "dispatch": "ses_wf502highebodych117instru00f4d6ebe96d", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r17-75fd2327/artifact/body-ch12-12d330f9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r17-75fd2327/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r17", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — 表格「谁消费它」引用 `ENTRY(__k_unpaged_MINIX)`，但 `ENTRY` 指令与 `MINIX` 入口符号在本切片从未出场，读者只能猜 — 删掉该格，或补半句「`MINIX` 是链接脚本的入口符号，`ENTRY` 把它写进 ELF 入口」 — 依据: outline-ch12:§2.1
- 未落地前置: §1.2:CR3（页目录基址寄存器到 §2.4 才定义）；§1.0:01 篇交接载荷（Multiboot/kinfo 未列入前置）；§2.5:tss_init（TSS 属第 3 章未指路）

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）, outline-ch12:§本质 / 大纲原则
- §1.0 OK — 依据: outline-ch12:§1.0, outline-ch12:§1.1
- §1.1 OK — 依据: outline-ch12:§1.1, outline-ch12:§本质 / 大纲原则
- §1.2 OK — 依据: outline-ch12:§1.0
- §1.3 OK — 依据: outline-ch12:§1.0
- §1.4 OK — 依据: outline-ch12:§1.2, outline-ch12:§构件声明
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — 依据: outline-ch12:§2.4, outline-ch12:§2.7
- §2.4 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — 依据: outline-ch12:§2.7
- §2.8 OK — 依据: outline-ch12:§2.8, outline-ch12:§构件声明

## Probes
- 新概念: Ch1 四时刻、PT_LOAD、VMA/LMA、恒等映射/高半、符号值 vs 可访问性、J1–J4；Ch2 位置计数器与 AT()、LOADADDR、对象改名（文件名前缀/符号前缀）、入口寻址（立即数 vs 相对位移）、建表五步、大页位表、栈落点。
- 依赖图: §1.1→§1.2；§2.1→§2.2→§2.2A；§2.3 先引用 §2.4/§2.5、再由它们兑现；§2.5→§2.7→§2.8。
- 工作记忆峰值: §2.4 最高（CR0/CR3/CR4、五个函数、两张大表）；五步表与 §2.4.1 位表已分块，未到读不下去。
- 掌握物: §1.4 回收四时刻与 J1–J4；§2.8 表把 J1–J4 映回 §2.1–§2.5，与大纲「学会什么」对齐。
- 节序判定: §2.3 先入口、§2.4 建表、§2.5 收栈，与大纲节序不同但 §2.0 已说明理由；两个悬念（栈落点、映射）都在下文兑现，可保留。
- 结构判定: 构件声明核对通过——Ch1 §1.4、Ch2 §2.8 小结都在场，正文没有「失败对照」标题；三处 ARM 对照段（§2.2A/§2.3/§2.7）都点了「语义同一」。
- 定义次序: §1.1 表先用「恒等映射/高半」，两行后才给定义；同节内可接受。
- 可删句: §2.5 第一段已预告「交回空闲内存」，第二重后果又完整展开，前一处可删。
- 待澄清: §2.3 的 `call kmain` 会压返回地址，与 J4「不返回」的关系只有一句断言；补半句「返回即落入 `hang`」更顺。

SUBAGENT WORK END
