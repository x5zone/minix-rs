<!-- wf5 {"body_sha": "8f3bc2753b941234e308cbc13dd9a024a5ec7c4b654e232b1de6c082c3ff0898", "commit": "351c50ce550231f86747013a11cab34cfa7d517a", "dispatch": "ses_wf502highebodych122instru7a222b80e795", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r22-1e2e8234/artifact/body-ch12-51e5f132.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r22-1e2e8234/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r22", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.0 — 导读括注「§2.6 不在本篇，§2.7/§2.8 编号沿用上游大纲」把读者不可见的中间产物（上游大纲）写进正文，属 meta 引用。 — 删掉该括注，路线写成「…→ARM32 对照（§2.7）→小结（§2.8）」即可。 — 依据: outline-ch12:§Ch2 大纲（C 源码分析）

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、§1.0；章首段是散文，先提四时刻问题，只承诺四时刻模型与 J1–J4。
- §1.0 OK — 对照 outline-ch12:§1.1；导读给两样前置基础与 §1.1→§1.4 路线，不堆目录。
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1；四时刻表每行有决定者、产物、判据，VMA/LMA、恒等映射、高半均行内定义。
- §1.2 OK — 对照 outline-ch12:§1.0；J1–J4 各有可观测判据与破坏后的第一现场，并指回 §2.1/§2.4/§2.5/§2.3。
- §1.3 OK — 对照 outline-ch12:§1.0；范围表列清 01/03/04/05/07 篇归属，衔接段说明 pre_init 与两次跳转的边界。
- §1.4 OK — 对照 outline-ch12:§1.2；小结回收四时刻、J1–J4 与符号值/可访问性区分，不新增事实。
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）；章首段说明 C 树是真值来源，预告只读主线所需代码。
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）；路线完整，入口先于映射讲的理由已交代；meta 括注见 [P3]。
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1；先双基址后 AT() 解码，三种写法成表，反例分两处。
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4；筛选→读入目标→对账三步，LOADADDR 掩码与 §2.1 的 AT() 桥接。
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.2、§2.3；改名规则、两套命名机制、对象落点表与 ARM 差异均有落点，mpx.o 例外为 §2.5 铺路。
- §2.3 OK — 对照 outline-ch12:§2.4；入口寄存器→四条指令→两种寻址→ARM 对照→三条推演，J4 落点明确。
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3；五步表先总后分，三个函数逐个解码，位表与头文件注释勘误收在同节的位定义小节。
- §2.5 OK — 对照 outline-ch12:§2.3；三条证据各排除一种可能，结论落到高半并回接 J2，低半假设给双重后果。
- §2.7 OK — 对照 outline-ch12:§2.7；入口、调用、返回、换栈、跳转五项成表，两次点明“语义同一”。
- §2.8 OK — 对照 outline-ch12:§2.8；四时刻表回收 C 产物与结论，J1–J4 映射与三处架构差异一并收束。

## Probes
- 未落地前置: §2.3 multiboot_info / MULTIBOOT_INFO_MAGIC — Multiboot 协议与 multiboot_info 字段布局未在本篇建立（属 01 篇交接载荷），正文只按寄存器约定使用。
- 未落地前置: §2.4 PAE — 代码节选括注只说省略号处是“PAE 能力检查”，正文没有解释 PAE 是什么、为何在这里检查。
- 结构判定: 链接→装载→布局→入口→映射→栈→ARM 对照→小结的次序成立；入口先于映射的理由已在 §2.0 交代，四时刻语义次序未被讲序打乱。

SUBAGENT WORK END
