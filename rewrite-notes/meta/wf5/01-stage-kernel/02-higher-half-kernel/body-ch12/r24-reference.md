<!-- wf5 {"body_sha": "dc5796a7ea8d653f8e7194e70eda85f0e46a49bb9cf28d21f9fcfbc4e620c04e", "commit": "f04ca21524014a08fa93cab9053c6570d99a7a23", "dispatch": "ses_wf502highebodych124refere86d21ae18d6d", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r24-07483881/artifact/body-ch12-a0a9ff63.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r24-07483881/reference.prompt.md": 1.0}, "role": "reference", "round": "r24", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
（无）

## Verdicts
- §1 OK — 对照 §1.0、§1.1（outline-ch12:§1.0）
- §1.0 OK — 对照 §1、§1.1
- §1.1 OK — 对照 §1.2、§1.0（outline-ch12:§1.1）
- §1.2 OK — 对照 §1.1、§2.1、§2.3、§2.4、§2.5
- §1.3 OK — 对照 §1.4（outline-ch12:§构件声明）
- §1.4 OK — 对照 §1.2、§2.8
- §2 OK — 对照 §2.0（outline-ch12:§Ch2 大纲（C 源码分析））
- §2.0 OK — 对照 §2.1、§2.2A、§2.7、§2.8
- §2.1 OK — 对照 §1.2、§2.2A（fact:fact#F1）
- §2.2 OK — 对照 §2.1、§2.2A（fact:fact#F4）
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 §2.1、§2.2、§2.5（fact:fact#F1）
- §2.3 OK — 对照 §1.2、§2.4、§2.5（fact:fact#F2）
- §2.4 OK — 对照 §1.2、§2.2A（fact:fact#F3）
- §2.5 OK — 对照 §2.2A、§2.4（fact:fact#F3）
- §2.7 OK — 对照 §2.2A、§2.3、§2.5
- §2.8 OK — 对照 §1.2、§2.1、§2.2、§2.4、§2.5

## Probes
- 缺数字: §1.1 的「高半」只写成「高地址虚拟区间」，没有给出 0xF0400000；具体基址到 §2.1 才出现。
- 回读: §2.5 的结论依赖 §2.4 的 pg_mapkernel 跨度，文中重述了 [kern_vir_start, kern_vir_start + kern_kernlen) 区间，回读成本低。
- 结构判定: §2.0 导读交代了入口先于映射的编排理由与 §2.6 缺号，§2.8 回收成 J→节索引；随机抽 §2.2A、§2.5、§2.8 都能在节内拿到答案。
- 分段: §2.4 是全章最长节，三个函数没有独立小标题，靠「逐条解码」列表分段；全文搜索仍可定位。

SUBAGENT WORK END
