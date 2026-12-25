<!-- wf5 {"body_sha": "781e0b39c7142ce97dc3bf62898907a0702e9a3d39f9726b9f1dd9fc056fcd42", "commit": "f67129e9464ae8e238abeb0d8719fadbed24f45b", "dispatch": "ses_wf502highebodych144naviga259773e2151e", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r44-db0079fb/artifact/body-ch12-f9d43cb7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r44-db0079fb/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r44", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
（无）

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.0, §1.4；章首段与 §1.0 路线给出全章地图，§1.4 回收总纲。
- §1.0 OK — 依据: outline-ch12:§1.0, §1；先给两条基础与阅读路线，并逐节指出落点。
- §1.1 OK — 依据: outline-ch12:§1.1, outline-ch12:§1.2, fact:fact#F1；术语行内定义，四时刻表后直接给出展开位置。
- §1.2 OK — 依据: outline-ch12:§1.0, outline-ch12:§1.1；J1–J4 表以可观测判据和失败现场定位，跨节指路齐全。
- §1.3 OK — 依据: outline-ch12:§1.0, outline-ch12:§构件声明；范围表与衔接清单明确归属和后续篇指针。
- §1.4 OK — 依据: outline-ch12:§1.2；小结回收四时刻与 J1–J4，并交给 Ch2。
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, §2.0；章首一句承接 Ch1，随后给出 C 源路线。
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.1, outline-ch12:§2.7；路线覆盖各节并解释缺号与讲解顺序。
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F1；双基址、AT() 表和逐行解码可直接从标题定位。
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F4；按筛选、读入目标、对账三步展开，并指向 §2.1 与 §2.2A。
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.1, outline-ch12:§2.2, outline-ch12:§2.3；开头逐段列出 2.2A.1–2.2A.3 的分工。
- §2.3 OK — 依据: outline-ch12:§2.3, fact:fact#F3；五步表、函数解码与位表形成清晰层级。
- §2.4 OK — 依据: outline-ch12:§2.4, outline-ch12:§2.7, fact:fact#F2；先入口控制流再换栈与两种寻址，并指向 §2.5 与 §4.4。
- §2.5 OK — 依据: outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F3；以三处证据回答标题问题，结论前指回 J2。
- §2.7 OK — 依据: outline-ch12:§2.7, outline-ch12:§2.8；开头点明语义同一与差异表，并回指 §2.2A 与 §2.5。
- §2.8 OK — 依据: outline-ch12:§2.8, outline-ch12:§Ch3（不在本篇）；四时刻结论表与 J1–J4 索引收束全文。

## Probes
- 跳读点: §2.5 第一个解码条目（mpx.S 的 0x526F 魔术字）与栈落点判定无关，可跳过；§1.3 的衔接清单可按需查阅。
- 结构判定: 章标题、章首段、§1.0 与 §2.0 路线图、§1.4 与 §2.8 小结相互闭合，能先建立四时刻地图再进入 C 源细节。
- 孤儿概念: 未发现影响导航的孤儿概念；§2.5 末段 bootstrap_start/bootstrap_len 是为说明初始栈不被交回空闲链，仍服务于 J2。

SUBAGENT WORK END
