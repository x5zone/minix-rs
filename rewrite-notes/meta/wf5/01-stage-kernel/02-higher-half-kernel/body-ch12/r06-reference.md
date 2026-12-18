<!-- wf5 {"body_sha": "b3a0ef3366338188dcb2e5145e505c2153cae0d02e36e5d0b3c87d5b19e8d5ad", "commit": "e23e3287d0b3201b38bf82448db63bf0cafa66a5", "dispatch": "ses_wf502highebodych106refereb87b58eb2b28", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r06-e4bc9749/artifact/body-ch12-604af658.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r06-e4bc9749/reference.prompt.md": 1.0}, "role": "reference", "round": "r06", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
（无）

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.0
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.0, outline-ch12:§1.2
- §1.3 OK — outline-ch12:§本质 / 大纲原则
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, fact:pre
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2
- §2.3 OK — outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F1
- §2.6 OK — outline-ch12:§2.8

## Probes
- 缺数字: §2.2/LOADADDR（minix3/sys/arch/x86/include/loadfile_machdep.h）掩码 0x07ffffff 只保留低 27 位，即 128 MiB 装载窗口；正文未写出这个上界，镜像物理地址超过窗口时高位会被静默抹掉。
- 回读: §2.3 的 call 位移推导要回读 §2.1 的段布局，§2.4 的下标 961 要回读 §2.1 的 _kern_vir_base，§2.5 的第三行证据要回读 §2.2A 的 mpx.o 结论；三处都有显式指针，两次跳转内可达。
- 结构判定: §1.0/§2.0 两份导读加 §2.6 的 J1–J4 索引构成速查主干；抽查 §1.2、§2.1、§2.2A、§2.4.1、§2.5 五个入口，均在一到两次跳转内定位到答案。

SUBAGENT WORK END
