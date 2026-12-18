<!-- wf5 {"body_sha": "f7a2ff571050503fea0710969c74452d7294200168e73ffd957d0117f29a3086", "commit": "5fa5fa4fa56c23e9232ebfda5d99865369df005c", "dispatch": "ses_wf502highebodych121naviga908ee774e53b", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r21-2ae94f45/artifact/body-ch12-ca8c8c72.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r21-2ae94f45/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r21", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.0 — 小节序号从 §2.5 直接跳到 §2.7，导读路线里也没有交代，读者会疑心漏读一节；在 §2.0 路线末尾补半句“§2.6 不在本篇，§2.7/§2.8 编号沿用上游大纲”即可。依据: §2.5, §2.7
- [P3] §2.2A — 兄弟小节标题“2.2A.1 改名规则与对象落点”与“2.2A.2 名单、命名机制与对象落点说明”都承诺“对象落点”，读者分不清两节边界；把 2.2A.2 改为“名单与两套命名机制”即可。依据: §2.2A

## Verdicts
- §1 OK — 依据: §1.0, outline-ch12:§1.0
- §1.0 OK — 依据: outline-ch12:§1.0
- §1.1 OK — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.0
- §1.3 OK — 依据: outline-ch12:§1.0
- §1.4 OK — 依据: outline-ch12:§1.2
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — 依据: outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — 依据: outline-ch12:§2.7
- §2.8 OK — 依据: outline-ch12:§2.8

## Probes
- 跳读点: §2.4.1 建表位与常量 — 两张位表是查阅型内容，读完 §2.4 的五步表后可先跳过；但末尾“WP 注释与位号不符”那一行要回来读。
- 结构判定: Ch2 把入口（§2.3）排在运行期映射（§2.4/§2.5）之前，§2.0 已交代理由，按导读路线跳读不会迷路。
- 回读: §2.3 的补码位移推演需要回看 §2.1 的 VMA/LMA 分组，跳读时不要先跳过 §2.1 的两种寻址对照。

SUBAGENT WORK END
