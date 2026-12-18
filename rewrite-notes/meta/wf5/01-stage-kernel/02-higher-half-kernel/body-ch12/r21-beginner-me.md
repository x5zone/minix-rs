<!-- wf5 {"body_sha": "3bfae760e8c9186d7c9cd30c9509ffe16b5fbc8301e041ae9e5a59cd8c489308", "commit": "5fa5fa4fa56c23e9232ebfda5d99865369df005c", "dispatch": "ses_wf502highebodych121beginn200e797e95d0", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r21-2ae94f45/artifact/body-ch12-ca8c8c72.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r21-2ae94f45/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r21", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.0 — 导读路线从 §2.5 直接跳到 §2.7，正文没有一处说明 §2.6 为何缺席，读者会停下来检查自己是否漏读。— 在 §2.0 的路线句中注明 §2.6 的去向（不设或归属哪一节）。— 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — §2.2A.2 的「&symbol 在这里读的是链接脚本给这个符号赋的值，不是某个变量的地址」把「取地址」与「不是地址」并置，初学者会卡住。— 改成「链接脚本定义的是符号的地址而不是变量；&_kern_vir_base 取到的数值就是脚本赋的值」。— 依据: fact:fact#F1

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, fact:fact#F3
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.0, fact:fact#F2
- §1.3 OK — outline-ch12:§Ch1 大纲（理论）
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, fact:fact#F4
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — outline-ch12:§2.7, fact:fact#F2
- §2.8 OK — outline-ch12:§2.8, fact:fact#F1

## Probes
- 未读懂处: §2.3 的 call 位移推导——第一遍没跟上「括号内是小量、0xF0000000 按补码读作负 256 MiB 再回绕」这条链，第二遍代入数值才走通。
- 结构判定: Ch1→Ch2 的详略符合主线声明；§2.2A 的插入有 §2.0 的路线说明，没有打断主链。

SUBAGENT WORK END
