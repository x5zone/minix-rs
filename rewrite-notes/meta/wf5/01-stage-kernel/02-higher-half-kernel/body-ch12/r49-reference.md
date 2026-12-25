<!-- wf5 {"body_sha": "64a834ed18c3ded240cb6b34fc1f61986a54e07f5d9423f6711e5ceed9568c9f", "commit": "1bf9202721d35c73051aedfd513d01f6dc8d23e5", "dispatch": "ses_wf502highebodych149refere445b4b420448", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r49-d1b9fc08/artifact/body-ch12-3d9f0535.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r49-d1b9fc08/reference.prompt.md": 1.0}, "role": "reference", "round": "r49", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
（无）

## Verdicts
- §1 OK — §1, outline-ch12:§1.0, outline-ch12:§本质 / 大纲原则
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — §1.2, outline-ch12:§1.0, fact:fact#F3
- §1.3 OK — §1.3, outline-ch12:§1.0
- §1.4 OK — §1.4, outline-ch12:§1.2
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.1, §2.2, outline-ch12:§2.1, outline-ch12:§2.2
- §2.3 OK — §2.3, outline-ch12:§2.3, fact:fact#F3
- §2.4 OK — §2.4, outline-ch12:§2.4, fact:fact#F2
- §2.5 OK — §2.5, outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F3
- §2.7 OK — §2.7, outline-ch12:§2.7
- §2.8 OK — §2.8, outline-ch12:§2.8, fact:fact#F3

## Probes
- 缺数字: §2.2A.2 / minix3/minix/kernel/arch/i386/Makefile.inc — 只给「9 个显式对象 + 三个库清单合计 27 个被改名对象」，三个库清单各含 3/2/13 项的拆数与逐项名单未在章内列出，速查需开源文件。
- 回读: §2.5 — 「J2 的第二半」需回看 §1.2 的 J2 行确认所指，但冒号后的正文已自解释，不必真正回读。
- 查得: §2.3.1 — CR0/CR4 与 I386_VM_* 常量的值、位号、使用者一表可查，一次跳转即得。
- 查得: §2.4 — 两种寻址（绝对值 vs 相对位移）在节内表格收口，call 位移推导与 J4 反向推演均在同节。
- 可删句: §2.3 末段 — 「缓存属性两位只在……没有位级区分」与上一段末句「上界之下的空洞与保留区不在该条件内」语义重叠，可并句。
- 结构判定: §1.1 四时刻表与 §2.8 的 J1–J4 索引互为入口，从任意小节查某不变量的 C 落点不超过两次跳转。

SUBAGENT WORK END
