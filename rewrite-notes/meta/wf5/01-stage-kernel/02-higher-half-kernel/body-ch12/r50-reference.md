<!-- wf5 {"body_sha": "74852dc256bfc1408eb42ac5021c97e87d7aa8b5e2b7d18f0ba02b42ee4a74b0", "commit": "8eeaae81e732851c829a6f8eccec568886dd7622", "dispatch": "ses_wf502highebodych150referefa0dc4ef0edd", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r50-fed95ab6/artifact/body-ch12-c9ae9b37.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r50-fed95ab6/reference.prompt.md": 1.0}, "role": "reference", "round": "r50", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P3] §2.1 — 写法对照表 `AT(_kern_phys_base)` 行的“本脚本里的例子 / 对照”格用“反例，见下文 `AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)` 的对比”指路，但下文对比段没有标题或锚点，查表时需滚动定位 — 把该格改为“反例，见本节下两段（LMA 重叠）”或给对比段加可引用小标题 — 依据: outline-ch12:§2.1、fact:fact#F1

## Verdicts
- §1 OK — 依据: outline-ch12:§本质 / 大纲原则、outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 依据: outline-ch12:§1.0、outline-ch12:§Ch1 大纲（理论）
- §1.1 OK — 依据: outline-ch12:§1.1
- §1.2 OK — 依据: outline-ch12:§1.0、outline-ch12:§1.1
- §1.3 OK — 依据: outline-ch12:§1.0
- §1.4 OK — 依据: outline-ch12:§1.2
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）、outline-ch12:§本质 / 大纲原则
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 依据: outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.1、outline-ch12:§2.2、fact:fact#F1
- §2.3 OK — 依据: outline-ch12:§2.3、fact:fact#F1、fact:fact#F3
- §2.4 OK — 依据: outline-ch12:§2.4、fact:fact#F2、fact:fact#F3
- §2.5 OK — 依据: outline-ch12:§2.3、outline-ch12:§2.4、fact:fact#F3
- §2.7 OK — 依据: outline-ch12:§2.7
- §2.8 OK — 依据: outline-ch12:§2.8

## Probes
- 缺数字: §2.2A.2 — 只给“9 个显式对象 + 三个库清单 = 27 个对象被改名”的总数，未列 27 项速查名单，核对某对象是否在列须打开 i386/Makefile.inc。
- 回读: §2.4 的 call 位移推导要回读 §2.1 的 `_kern_offset` 与低半三段分组；§2.5 的段归属判定要回读 §2.2A 的改名名单与 §2.1 的 `AT()` 分组；两处正文都已带 § 指针，跳转顺畅。
- 结构判定: §1.1 四时刻表、§1.2 J1–J4 表与 §2.8 汇总表构成三级速查路径；随机抽查 J1–J4、`AT()`、`LOADADDR`、CR0/CR4 位与 `k_initial_stktop` 落点均可在 1–2 跳内命中。

SUBAGENT WORK END
