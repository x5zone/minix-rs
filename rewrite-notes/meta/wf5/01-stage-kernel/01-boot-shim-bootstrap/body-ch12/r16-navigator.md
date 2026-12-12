<!-- wf5 {"body_sha": "91b2aed7bd54760309b14ecb3c36929411dd613f078c86d72cef4791bad13f7d", "commit": "7c0839c8ae2003103e00a90a78deb918b36dd6df", "dispatch": "ses_wf501bootbodych116navigaea48416dded4", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r16-e7540e47/artifact/body-ch12-51651918.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r16-e7540e47/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r16", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.1 — “`endpoint` 属 IPC 篇”只给主题名、没有篇号或链接，读者无法定位到具体章节。 — 改为“`endpoint` 属 IPC 篇（[12 篇](12-ipc-core.md)）”。 — 依据: outline-ch12:§1.1

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§构件声明
- §1.0 OK — outline-ch12:§1.0, fact:fact#F1
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F3
- §1.4 OK — outline-ch12:§1.4
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, outline-ch12:§构件声明
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F2

## Probes
- 跳读点: §1.4 的十一行自检表与 §2.3 的五步清单可在首读跳过，读完 §2.2 的字段表再回来核对。
- 结构判定: 标题给出三对象/四不变量/多路径，§1.0 给三问，§1.1–§1.3 逐层回答，§2 按 kmain 代码序落地；跳读路径成立。
- 孤儿概念: 主线概念均有定义；`endpoint` 的“IPC 篇”指向未给篇号，见 Findings 的 P3。
- 未读懂处: §2.1 的 `svc #00` 与 `POORMANS_FAILURE_NOTIFICATION` 只作边界注记，未解释指令/宏含义，不影响主线。
- 回读: §1.2 的 I1–I4 与 §2.1 的三步表、§2.3 的五步清单编号一致，回读无需重排。
- 可删句: 未发现必须删的句子；§1.3 末段两次“Ch3 §3.6”可合并，属可选。
- 章末结论: §2.3 小结用两次 memcpy、断言、覆盖、cstart 边界与 env_get 来源收束，三个对象的窗口清楚。

SUBAGENT WORK END
