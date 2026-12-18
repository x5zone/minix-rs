<!-- wf5 {"body_sha": "a55b8b28b9d539e3bc51ca2c53173f9edbc504b34a57a803f2bba831ec2b1c84", "commit": "893a9edfe354b6ee8d2d767fe78edbf13aac7b57", "dispatch": "ses_wf502highebodych111navigae0247e962965", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r11-e2c8d00b/artifact/body-ch12-c96e249f.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r11-e2c8d00b/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r11", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.2A — 「规则体只有一条命令」bullet 里 `kmain` 定义改名与 objcopy 加前缀各重复一遍，读者会误以为第二遍在说另一套机制。 — 删去第二遍重复句，保留首述。 — 依据: §2.1, §2.2

## Verdicts
- §1 OK — 对照 outline-ch12:§本质 / 大纲原则 与 outline-ch12:§1.0：首段给出总问题与本章范围，四时刻主线可建立。
- §1.0 OK — 对照 outline-ch12:§1.0：导读先给前置概念，再给 §1.1→§1.4 路线，可跳读。
- §1.1 OK — 对照 outline-ch12:§1.1 与 fact:fact#F1：四时刻表每行带判据与展开位置；VMA/LMA、恒等映射、高半均首次定义。
- §1.2 OK — 对照 outline-ch12:§1.0：J1–J4 各有不变量、可观测判据与第一现场，且 §2.6 有回查索引。
- §1.3 OK — 对照 outline-ch12:§1.0：范围表逐项给出归属篇目，衔接条目与 01 篇同一套语义。
- §1.4 OK — 对照 outline-ch12:§1.2：四条小结回收四时刻、J1–J4 与符号值/可访问性，并交给 Ch2。
- §2 OK — 对照 §1.4 与 §2.0：首段承接 Ch1，说明本章按 C 源展开、局部失败形态随节讲。
- §2.0 OK — 对照 §2.1, §2.2, §2.3, §2.4, §2.5：路线覆盖各节，并解释 §2.3 先于 §2.4 是为先交代控制流起点。
- §2.1 OK — 对照 outline-ch12:§2.1 与 fact:fact#F1：标题、首段与双地址/AT() 表一致。
- §2.2 OK — 对照 outline-ch12:§2.2 与 fact:fact#F4：筛选、读入目标、对账三步与首段声明一一对应。
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 §2.1, §2.2 与 outline-ch12:§本质 / 大纲原则：首段接着 §2.1 的段收法讲对象名，两套机制用表分开；[P3] 重复句见 Findings。
- §2.3 OK — 对照 outline-ch12:§2.4, outline-ch12:§2.7 与 fact:fact#F2：入口寄存器、两种寻址、ARM 对照与三条推演都在本节，§2.4/§2.5 指路可查。
- §2.4 OK — 对照 outline-ch12:§2.3 与 fact:fact#F3：五步表→三个函数→§2.4.1 位表层层收窄，次序反例有明确入口。
- §2.5 OK — 对照 outline-ch12:§2.3 与 fact:fact#F3：标题提问由三处证据表回答，结论回扣 J2，并引用 §2.2A 的名单判据。
- §2.6 OK — 对照 outline-ch12:§2.8：四时刻汇总表、J1–J4 索引与架构差异段收束本章，末句交给 Ch3。

## Probes
- 跳读点: §2.6 的小结表与 J1–J4 索引可直接当全章回查入口，读完 §1.2 后跳到那里即可定位每条不变量的 C 落点。
- 结构判定: §1.0 与 §2.0 两处导读加 §1.4/§2.6 两处小结，让两章都能先建图再跳读；§2.0 还说明了 §2.3 先于 §2.4 的非语义次序。
- 可删句: §2.2A「规则体只有一条命令」bullet 的第二遍「kmain 的定义由 proto.h 宏改名」与重复的 objcopy 说明。

SUBAGENT WORK END
