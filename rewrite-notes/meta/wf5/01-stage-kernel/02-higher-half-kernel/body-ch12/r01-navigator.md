<!-- wf5 {"body_sha": "c21831502a66589e882f013fa30b69a00d92e90f6d203412f299c0fe7cbc8050", "commit": "87ff43cc746f7c20980de43efb16a7825aff6a7f", "dispatch": "ses_wf502highebodych101naviga9d4a4337fc54", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r01-c9c6c29f/artifact/body-ch12-86a4a3d7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r01-c9c6c29f/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P1] §2 — 缺大纲 §2.2 的「ELF 程序头与段装载」：`loadfile`/`internalize_phdr`/`LOADADDR` 在本切片都没有落点，§2.6 却把它指到 01 篇 2.2 节，而 §1.3 的衔接说「把字节解释成镜像」归 02。最小修法：补一节按 outline §2.2 的三锚点对账，或在 §2.0 明说归 01 并回改大纲。依据: outline-ch12:§2.2, fact:fact#F4
- [P2] §1.3（章末） — 末段之后直接跟 `---`（中间没有空行），CommonMark 会把整段解析成 setext H2：分隔线消失，目录里多出一个巨标题。最小修法：`---` 前补一个空行（或删掉分隔线）。依据: §1.1
- [P3] §1.1 — 表里「直核路径」「v1 路径」「按形态分」都只出现这一次且没有定义，读者不知道 v1 和「形态」各指什么。最小修法：删去括注，或在首次出现处补一句定义。依据: outline-ch12:§1.1
- [P3] §1.2 — J2–J4 的判据用了 `Step 1/2/2b/2c/3`、`HigherHalf`、`kernel_boot_stack_*` 这类只在后几章才定义的实现名，本章既无落点也无指路。最小修法：加「详见第 4 章」或换成语义描述。依据: outline-ch12:§1.0
- [P3] §1.3（章末，§2.6 同形） — 「失败现场」块没有标题，`#### 小结`/`#### 术语` 又挂在末节之下，目录会把章级收束读成末节的子节。最小修法：给失败块加标题，并把小结/术语提升为 `###`。依据: outline-ch12:§构件声明
- [P3] §2.1（`kern_vir_start` 段） — 「在它的来源是链接脚本的第一行常量」不成句（疑为「而」），读者在这里会卡一下。最小修法：改成「它的来源是 kernel.lds 第一行的 `_kern_vir_base`」。依据: §2.1
- [P3] §2.2（末句） — 「`mpx.o` 那一行是后一小节的入口」指错：下一节 §2.3 讲 `head.S` 跳转，`mpx.o` 的落点判定在 §2.5（§2.3 自己也指向 §2.5）。最小修法：改成「§2.5 的入口」。依据: §2.5
- [P3] §2.3（末段） — 说「可访问性由 `pre_init` 的五步建表在此之前完成」，但五步的定义在下一节 §2.4，此处没有指路，先读 §2.3 的读者不知道五步是什么。最小修法：加「（五步见 §2.4）」。依据: §2.4
- [P3] §2.4（入口约定） — 大纲 §2.4 的「%eax=magic、%ebx=multiboot_info」只在 pre_init 节选里隐式出现；§2.3 的 ARM 对照也没有 `bl pre_init`/r0-r1。最小修法：在节选前补一句入口约定，ARM 处补一句对应寄存器。依据: outline-ch12:§2.4, fact:fact#F2

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, fact:pre
- §1.0 OK — outline-ch12:§1.0, fact:pre
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.0, fact:fact#F3
- §1.3 OPEN — 依据: §1.1
- §2 OPEN — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）, fact:pre
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — outline-ch12:§2.4, fact:fact#F3
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F1
- §2.6 OK — outline-ch12:§2.8, fact:fact#F3

## Probes
跳读点: §2.4.1 位/掩码表 — 速查性质：位值在 §2.4 正文与 vm.h 锚点都已出现，跳读不影响 §2.5 的落点判定。
可删句: §1 概述首段与 §1.0「问题入口」问的是同一件事（同一份 ELF 的多个身份），两处留一处即可。
回读: §1.2 的 J1 行一句话里同时给 C 侧分组与 Rust 生产镜像两个判据对象，需要读两遍才分得开。

SUBAGENT WORK END
