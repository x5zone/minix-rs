<!-- wf5 {"body_sha": "5a6390932f0baaacce09041151bc188707e049225dc7190b6a00e048f7540a09", "commit": "6ee44841dd6b17ddbb253fe4115669f5c780aaa3", "dispatch": "ses_wf502highebodych116navigad3b373409267", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r16-d75437d0/artifact/body-ch12-c4dbf0e5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r16-d75437d0/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r16", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.0 — 导读路线从 §2.5 直接跳到 §2.7，未交代 §2.6 为何缺号，按编号找 §2.6 的读者会落空。 — 在 §2.0 路线里加一句「§2.6 编号沿用上游大纲、本篇无此节」，或说明编号来源。 — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- [P3] §2.1 — `.usermapped_glo`/`.usermapped` 首次出现时只当段名使用，正文从未说明它是共享映射节；01 篇还把它注明为「02 篇定义」。 — 首次出现处补一句它的含义（内核与用户态共享的映射节），或注明该概念的定义位置。 — 依据: fact:fact#F1
- [P3] §2.7 — 标题「ARM32 对照」覆盖整章对照，正文只对照入口寄存器、换栈与跳转；`.startup` 段名与 `k_initial_stack` 段归属等 ARM 差异散在 §2.2A/§2.5，§2.8 又把它们算进「进入」的三处差异。 — 把标题收窄为「ARM32 入口对照」，并在 §2.7 首段加一句指向 §2.2A/§2.5 的其他 ARM 差异。 — 依据: outline-ch12:§2.7, fact:fact#F2

跳读点: §2.5 `k_initial_stktop` 落在哪一段 — 可在 §2.4 之后独立跳读：它只依赖 §2.2A 的 `mpx.o` 落段结论与 §1.2 的 J2，不需要先读完 §2.3 的位移推导。

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.0
- §1.3 OK — outline-ch12:§1.0
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A OK — outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — outline-ch12:§2.7, fact:fact#F2
- §2.8 OK — outline-ch12:§2.8

## Probes
- 结构判定: 章序是链接→装载→入口→映射，与 §1.1 的四时刻语义次序（链接→摆放→映射→进入）不同；§2.0 已用一句说明入口先讲的理由，判定可接受，不影响跳读。
- 回读: §2.1 的「（第二处）」反例要回看上一段才知道第一处是 `AT(_kern_phys_base)` 的反例。
- 可删句: 未发现整句删去后语义不变的句子。

SUBAGENT WORK END
