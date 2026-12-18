<!-- wf5 {"body_sha": "530405c9c9451f9abc36cc2d14b883f76d4978723cf908ba00529faddff6cc69", "commit": "e359d005be0980094ff703766f20581355ddba4a", "dispatch": "ses_wf502highebodych123refere651c46b49760", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r23-66536edb/artifact/body-ch12-fea3186b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r23-66536edb/reference.prompt.md": 1.0}, "role": "reference", "round": "r23", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
（无）

## Verdicts
- §1 OK — 依据: outline-ch12:§1.0, §1.2
- §1.0 OK — 依据: outline-ch12:§1.0, §1.1
- §1.1 OK — 依据: outline-ch12:§1.1, §1.2
- §1.2 OK — 依据: outline-ch12:§1.0, §2.1
- §1.3 OK — 依据: outline-ch12:§1.0, §1.4
- §1.4 OK — 依据: outline-ch12:§1.2, §2.8
- §2 OK — 依据: outline-ch12:§2.1, §2.0
- §2.0 OK — 依据: outline-ch12:§2.1, §2.2
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: §2.1, fact:fact#F1
- §2.3 OK — 依据: outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — 依据: outline-ch12:§2.7, fact:fact#F2
- §2.8 OK — 依据: outline-ch12:§2.8, §2.4

## Probes
- 缺数字: §2.5 的证据表只给文件锚点，没有给 §2.2A.2 名单表与 §2.4 跨度推导的坐标；查 k_initial_stktop 落点需回读两节
- 回读: §2.3 的 call 位移推导用到“低半三段”与“usermapped 两段跨度”，这两个量只在 §2.1 定义，该段没有指回 §2.1
- 结构判定: §2.2A 及其 2.2A.1–2.2A.4 没有目录入口，按节查阅只能滚动；§2.0 导读只列到 §2.2A

SUBAGENT WORK END
