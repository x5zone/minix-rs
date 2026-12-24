<!-- wf5 {"body_sha": "ecdada116f65c5c7d12d259bba845247c6e3c94ee8af2adc8534737877acdd3f", "commit": "52815d5ee6056aa056133e113d96aae797a2a5c0", "dispatch": "ses_wf502highebodych130refere7e34c1f3aced", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r30-8391d057/artifact/body-ch12-7e4b68f5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r30-8391d057/reference.prompt.md": 1.0}, "role": "reference", "round": "r30", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
（无）

## Verdicts
- §1 OK — 对照 outline-ch12:§1.0、outline-ch12:§构件声明、fact:pre
- §1.0 OK — 对照 outline-ch12:§1.0、outline-ch12:§Ch1 大纲（理论）
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.0、outline-ch12:§1.1、outline-ch12:§2.1
- §1.3 OK — 对照 outline-ch12:§1.0、fact:pre、fact:fact#F3
- §1.4 OK — 对照 outline-ch12:§1.2、outline-ch12:§构件声明
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、outline-ch12:§构件声明
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、outline-ch12:§2.1
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 RESOLVED — F-1eacc1be096e — "`ARM_SECTION_SIZE`，见 `minix3/minix/include/arch/earm/include/vm.h`"
- §2.3 OK — 对照 outline-ch12:§2.4、fact:fact#F2、fact:fact#F3
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F1、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.7 OK — 对照 outline-ch12:§2.7、outline-ch12:§构件声明
- §2.8 OK — 对照 outline-ch12:§2.8、outline-ch12:§Ch2 大纲（C 源码分析）

## Probes
- 缺数字: §2.4 pg_mapkernel — 正文只给 `_kern_size` 的符号来源与按 4MB 向上取整的规则，未给 `_kern_size` 的具体数值或占用页目录项数，查不到映射跨度的确切数字。
- 缺数字: §2.3 `call kmain` — 位移只写成含 `kmain 在 .text 内的偏移` 的符号表达式，未给链接后的具体位移值，参考查阅需自行链接才能得到。
- 回读: §2.5 的 `__k_unpaged_` 前缀判定需回读 §2.2A 的改名规则（正文已给指针，跳转可达）。
- 速查: §1.2 表可一次查到 J1–J4 判据与第一现场；§2.4.1 位表可一次查到本篇用到的常量、值与使用步骤。
- 结构判定: 16 个位置均可一跳定位；§2.2A.3 的 ARM 映射粒度锚点路径修复后可直接打开。
SUBAGENT WORK END
