<!-- wf5 {"body_sha": "57eb619d3335d19ab8da846e1fb98ca095c869cb65edf76f56d501ce2362da15", "commit": "b8e58ec410f9141e38de1cadb843edb7e127a34e", "dispatch": "ses_wf502highebodych132refereaef43511d63b", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r32-f7aa6c64/artifact/body-ch12-b44995ae.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r32-f7aa6c64/reference.prompt.md": 1.0}, "role": "reference", "round": "r32", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.0 — 导读把两条前置基础、PDE/页错误定义与阅读路线压进一个含嵌套括号的长句，查阅时难以一眼定位 — 拆成三条列表行（ELF 程序头 / 分页直觉 / 路线），把 PDE 与页错误解释从括号中拆成独立短句 — 依据: §1.0, outline-ch12:§1.0
- [P3] §1.1 — 四时刻表「映射」行的判据在括号内再嵌括号（非 DRAM 说明与保守取整），扫表时信息层级过深 — 单元格只留「设备寄存器或空洞区间（见 §2.4）」，细节移到表后一句 — 依据: §1.1, §1.2

## Verdicts
- §1 OK — §1.2, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1
- §1.2 OK — §1.2, outline-ch12:§1.0
- §1.3 OK — §1.3, outline-ch12:§本质 / 大纲原则
- §1.4 OK — §1.4, outline-ch12:§1.2
- §2 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, fact:fact#F1
- §2.2 OK — §2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.2A, fact:fact#F1
- §2.3 OK — §2.3, fact:fact#F2
- §2.4 OK — §2.4, fact:fact#F3
- §2.5 OK — §2.5, fact:fact#F3
- §2.7 OK — §2.7, outline-ch12:§2.7
- §2.8 OK — §2.8, outline-ch12:§2.8

## Probes
- 缺数字: §2.4.1 只列页表位与 CR0/CR4 位，链接基址 0x00400000 / 0xF0400000 / 0xF0000000 与 K_STACK_SIZE 4096 未集中成速查表，查常量需跨 §2.1/§2.4/§2.5
- 回读: §2.3 的 call 位移公式依赖 §2.1 的低半总长与 usermapped 两段跨度，正文已给 §2.1 指针，可一跳回看
- 结构判定: 四时刻表、J1–J4 表、位常量表与 §2.8 落点索引构成速查骨架，抽查 §2.1/§2.4/§2.5/§2.7 均在一跳内查到答案
- 速查: 随机查“k_initial_stktop 值”“CR0.WP 位号”“961 下标推导”“ARM32 物理基址”均在本节内得到答案

SUBAGENT WORK END
