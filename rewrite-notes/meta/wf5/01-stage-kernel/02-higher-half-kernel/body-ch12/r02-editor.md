<!-- wf5 {"body_sha": "a628fb60641d15994f2d6f7e25d5326e75e6049ae6efb05cb1b46dbc9341ce2a", "commit": "78e462fd6121c1c8c78c7639bde6645338479e4e", "dispatch": "ses_wf502highebodych102editor9f052ace0818", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r02-0f7bfef9/artifact/body-ch12-8b13cf57.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r02-0f7bfef9/editor.prompt.md": 1.0}, "role": "editor", "round": "r02", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.3 — 逐行解码已重编号（`call` 是第 6 条），后文仍写「第 4 条的相对位移」，指路失配。 — 把「第 4 条」改为「第 6 条」。 — 依据: §2.3
- [P3] §2.4 — 「`pre_init()` 的函数体共八条语句」一句把同一枚举写了两遍（文字枚举后又写「+」式枚举）。 — 删去第二个枚举，只留一处。 — 依据: §2.4
- [P3] §2.1 — 「这一段落远高于引导器报告的内存上界」中「段落」误指地址区间。 — 改为「这一段地址远高于……」。 — 依据: §2.1

## Verdicts
- §1 OK — §1.1–§1.4, outline-ch12:§Ch1 大纲（理论）
- §1.0 RESOLVED — F-cade4998eee1 — "术语在首次出现处定义，实现细节留到后续章节"
- §1.1 RESOLVED — F-432920f998ac — "树内自引导路径（自行装载镜像的引导器）"
- §1.1 RESOLVED — F-65539bdc0d43 — "判据列引用 §1.2 的 J1–J4；这里 VMA 指虚拟地址"
- §1.2 RESOLVED — F-07cb97a43e66 — "按可加载段分组核对 `vaddr − paddr`"
- §1.3 RESOLVED — F-1808c765a601 — "本篇覆盖“从镜像文件到高半 `kmain`”这一段。"
- §1.3 RESOLVED — F-680bb074cc0a — "Direct Map 的完整机制 | `07-cross-space-init.md`（本篇只在接口处给指针"
- §1.3 RESOLVED — F-9743e63757b4 — "符号值在分页开启前就确定，可访问性在分页开启后才成立。"
- §1.4 OK — §1.1–§1.3, outline-ch12:§1.2
- §2 OK — §2.1–§2.7, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 RESOLVED — F-e9b11cece29e — "本章按链接、装载、运行期映射、入口四个时刻读 C 源码"
- §2.1 RESOLVED — F-9b024aa27e72 — "通常没有对应的 DRAM 支撑"
- §2.1 RESOLVED — F-e0dc599a30cb — "每个带 `AT()` 的段，装载地址 = 自己的虚拟地址 − 0xF0000000"
- §2.2 RESOLVED — F-799cfe949201 — "`loadfile_elf32.c` 按 ELF 程序头装载段体（按 `PT_LOAD` 过滤并以 `p_vaddr` 读入）"
- §2.2 RESOLVED — F-9f94ed9dadc0 — "以 `p_vaddr` 为读入目标，首个数据段（`marks[MARK_DATA] == 0` 时）记录 `marks[MARK_DATA] = LOADADDR(phdr[i].p_vaddr)`"
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.1, §2.2, outline-ch12:§2.1
- §2.3 RESOLVED — F-8dad734b3d37 — "入口约定（来自 `head.S` 的 `multiboot_init`）"
- §2.3 RESOLVED — F-ac162c0a0801 — "C 侧入口段在换栈前用 `mov $0, %ebp` 清零"
- §2.4 RESOLVED — F-6a2c521abe20 — "因此镜像跨距按 4MB 大页向上取整映射"
- §2.4 RESOLVED — F-a2fb114942e8 — "下表只列本篇论证实际用到的位与常量"
- §2.5 RESOLVED — F-c57f58ba8c1b — "名字上带 `__k_unpaged_` 字样**不是**判据"
- §2.6 RESOLVED — F-9911b67a80af — "先恒等后内核高半，最后才开分页"
- §2.7 OK — §2.1–§2.6, outline-ch12:§2.8

## Probes
- 可删句: §1 章首段与 §2 章首段的「不设独立失败对照节」是写作策略元注释，删去不影响读者理解。
- 结构判定: Ch1 无代码块、无独立失败对照，小结在 §1.4；Ch2 以 C 节选支撑主线，局部失败形态随节出现，小结在 §2.7。
- 位置说明: F-e0dc599a30cb（961 算式）与 F-9f94ed9dadc0（复算命令围栏）的修复文本位于 §2.2A，finding 记录位置分别为 §2.1 与 §2.2，本报告按记录位置填写。

SUBAGENT WORK END
