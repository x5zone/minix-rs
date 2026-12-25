<!-- wf5 {"body_sha": "098cf22fb60202afc5fda6d975a19a45bcec51ada9f7688d872baccee286dba2", "commit": "e22bf5aff811448fe48028b3351fc1675629ebc9", "dispatch": "ses_wf502highebodych143instrub082dbfcfc84", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r43-2d670ecc/artifact/body-ch12-9b4274ab.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r43-2d670ecc/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r43", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P2] §2.3 — 两处 Rust 侧前瞻（“恒等窗口策略”与“未登记的空洞/映射窗口”段）把 Ch4 设计结论带进 C 源分析并使用本章未定义概念，超出 Ch2 角色且增加工作记忆负荷 — 删去设计结论与未定义概念，仅保留“Rust 侧映射策略不同，见 §4.3”的指路 — 依据: §2.3, outline-ch12:§2.3, outline-ch12:§本质 / 大纲原则
- [P3] §2.5 — 末句括注引入未在本章定义的 Rust 标识符（`_start`、`kernel_boot_stack_top`、`kern_virt_base`、`kern_size`），与本节“k_initial_stktop 落段”判定无关 — 删去括注并改用“Rust 侧改由镜像尾现算栈顶（决策见 §3.3）”或整句移入 §3.3 — 依据: §2.5, outline-ch12:§2.3

## Verdicts
- §1 OK — 对照: §1, §1.1, §1.2, outline-ch12:§Ch1 大纲（理论）, outline-ch12:§构件声明
- §1.0 OK — 对照: §1.0, §1.1, outline-ch12:§1.0, outline-ch12:§构件声明
- §1.1 OK — 对照: §1.1, §1.2, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 对照: §1.2, §1.1, outline-ch12:§1.0, outline-ch12:§1.1
- §1.3 OK — 对照: §1.3, §1.2, outline-ch12:§1.0, outline-ch12:§构件声明
- §1.4 OK — 对照: §1.4, §1.2, outline-ch12:§1.2, outline-ch12:§Ch1 大纲（理论）
- §2 OK — 对照: §2, §2.0, outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§构件声明
- §2.0 OK — 对照: §2.0, §2.1, §2.3, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照: §2.1, §1.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 对照: §2.2, §1.1, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照: §2.2A 两段式布局：unpaged 段与高半段, §2.1, §2.2, outline-ch12:§2.2, fact:fact#F1
- §2.3 OPEN — 依据: §2.3, outline-ch12:§2.3, outline-ch12:§本质 / 大纲原则
- §2.4 OK — 对照: §2.4, §1.2, outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.5 OK — 对照: §2.5, §2.3, outline-ch12:§2.3, fact:fact#F1
- §2.7 OK — 对照: §2.7, §2.4, outline-ch12:§2.7, outline-ch12:§本质 / 大纲原则
- §2.8 OK — 对照: §2.8, §2.0, outline-ch12:§2.8, outline-ch12:§Ch2 大纲（C 源码分析）

## Probes
- 未落地前置: §2.7 只用“r0/r1 传入 pre_init（int argc, char **argv）”带过，未说明这是 ARM AAPCS 的前两参约定，读者难以与 §2.4 的 x86 压栈传参对照。
- 结构判定: Ch1 四时刻→J1–J4→范围→小结，Ch2 链接→装载→映射→入口（§2.5 回填栈落段）顺序连贯；§2.0 对 §2.6 缺号有说明。
- 构件核对: 大纲声明 Ch1/Ch2 失败对照=无，正文仅见教学要点要求的局部失败形态（§2.1/§2.2/§2.3/§2.4），未另设失败对照构件；小结、术语候选、章首句均落地。
- 三架构核对: §2.2A.3、§2.4、§2.7、§2.8 的对照段均点明共同语义（结构相同/分工相同/语义同一），无只并列机制不点共同语义的段落。
- 回读: §1.2 J1–J4 的指路到 §2.1/§2.2/§2.3/§2.4/§2.5/§2.7 均可落地；§2.3/§2.5 的 Rust 侧句见 Findings。
- 补注: §2.1 两个基址取值的理由（4MB 对齐便于重映射、高虚拟基址给用户态留最大虚拟空间）只留在代码英文注释，正文未用中文复述。

SUBAGENT WORK END
