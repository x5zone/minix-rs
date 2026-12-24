<!-- wf5 {"body_sha": "f2f11198fabce5fe5356cb1f1c9b198e76e3629a2f5dfbcddb70cb8c11bda16f", "commit": "39156c7adc53b62f0355a79ba6b63c47c727bf0c", "dispatch": "ses_wf502highebodych139instru72df85dc853f", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r39-aac927ce/artifact/body-ch12-5f412f80.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r39-aac927ce/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r39", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.1 — 平移一致段完整讲了 J1 却未点出 J1，§2.8 的「J1 → §2.1/§2.2」与 outline §2.1「对应 J1」在此缺少落点标记 — 在「低半 `.unpaged_*` 三段不带 `AT()`、平移量为 0——两组各自一致，不是全表一致」后补「（J1）」 — 依据: §2.1, outline-ch12:§2.1
- [P3] §2.7 — 对照段把共同语义写成「先设栈、再跳转」，未回收 J4 的「不返回」且未标 J4，而 §2.8 把 J4 索引到 §2.7 — 在「两架构语义同一：先设栈、再跳转」后补「且不返回（§2.3 的 hang 兜底）」并标「（J4）」 — 依据: §2.7, §1.2, outline-ch12:§2.7

## Verdicts
- §1 OK — 对照 §1.0, §1.1, §1.2, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 对照 §1.1, §1.2, §1.3, outline-ch12:§1.0
- §1.1 OK — 对照 §1.2, §1.3, outline-ch12:§1.1
- §1.2 OK — 对照 §1.1, §1.3, outline-ch12:§1.0
- §1.3 OK — 对照 §1.1, §1.4, outline-ch12:§1.0
- §1.4 OK — 对照 §1.1, §1.2, §1.3, outline-ch12:§1.2
- §2 OK — 对照 §1.4, §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照 §2.1, §2.2, §2.2A 两段式布局：unpaged 段与高半段, §2.3, §2.4, §2.5, §2.7, §2.8, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 §2.2, §2.4, outline-ch12:§2.1
- §2.2 OK — 对照 §2.1, §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.2
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 §2.1, §2.2, §2.3, §2.5, outline-ch12:§2.2
- §2.3 OK — 对照 §2.2A 两段式布局：unpaged 段与高半段, §2.4, §2.5, outline-ch12:§2.4
- §2.4 OK — 对照 §2.1, §2.2, §2.3, §2.5, outline-ch12:§2.3
- §2.5 OK — 对照 §2.2A 两段式布局：unpaged 段与高半段, §2.3, §2.4, outline-ch12:§2.3
- §2.7 OK — 对照 §2.3, §2.8, outline-ch12:§2.7
- §2.8 OK — 对照 §2.1, §2.2, §2.3, §2.4, §2.5, §2.7, outline-ch12:§2.8

## Probes
- 未落地前置: §2.3 / minix3/minix/kernel/arch/i386/head.S:multiboot_init — 正文引用调用 pre_init 前 `mov $0, %ebp` 清零帧指针，该指令未在本切片出现，依据指向 §4.4。
- 未读懂处: 无；§2.4 的掩码取整方向与 §2.3 的 call 位移回绕都用具体数值走了一遍，能顺读。
- 可删句: 无；§2.5 的 bootstrap 回收补充句服务于「栈不会被交回空闲链」的 J2 收尾，不建议删。
- 回读: §2.3 的 call 位移需回看 §2.1 的 `AT()` 与 §2.2A 的 `unpaged_` 改名表，正文已给全指针。
- 结构判定: 节序采用入口（§2.3）先于建表（§2.4），与四时刻语义次序不同，但 §2.0 已说明理由、§2.8 有完整回收索引；建议保留。
- 三架构判定: §2.2A.3、§2.3、§2.7、§2.8 的对照段均写明共同语义与实现差异，未出现只并列机制；riscv64 按大纲只作示意而未展开。
- 概念依赖: 新术语在 §1.1 先约定、在 §2.1–§2.5 逐一落地；未发现悬空或幽灵概念。
- 工作记忆: §2.4 的位常量集中到 §2.4.1 表回收，正文按论证需要出现；概念密度可接受。

SUBAGENT WORK END
