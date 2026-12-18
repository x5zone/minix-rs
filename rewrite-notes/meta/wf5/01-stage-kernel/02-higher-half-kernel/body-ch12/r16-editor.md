<!-- wf5 {"body_sha": "bff3e5f005ffb181a86c6f3eb492205dc33f93dcc0b18224bff8f2c69eae66a5", "commit": "6ee44841dd6b17ddbb253fe4115669f5c780aaa3", "dispatch": "ses_wf502highebodych116editor70886779783f", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r16-d75437d0/artifact/body-ch12-c4dbf0e5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r16-d75437d0/editor.prompt.md": 1.0}, "role": "editor", "round": "r16", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.4 — 同一段里三处措辞不准确：「它们为什么这里要用」语序颠倒，「同一句话」没有指代对象，「每一位都非法」把「表项带保留位」说成了所有位都非法。最小修法：分别改为「这里为什么用文件级变量」「这也说明」「每一条都带保留位的页目录」。依据: §2.4

## Verdicts
- §1 OK — 对照 §1、§1.0
- §1.0 OK — 对照 §1.0、§1.1
- §1.1 OK — 对照 §1.1、§1.2
- §1.2 RESOLVED — F-b03174217e2d — "装载页目录（把页目录基址写入 CR3）"
- §1.3 OK — 对照 §1.3、§1.4
- §1.4 OK — 对照 §1.4、§2
- §2 OK — 对照 §2、§2.0
- §2.0 OK — 对照 §2.0、§2.1
- §2.1 OK — 对照 §2.1、§2.2
- §2.2 OK — 对照 §2.2、§2.2A
- §2.2A 两段式布局：unpaged 段与高半段 RESOLVED — F-216fb1f7e98e — "名单里显式列了 9 个对象，并从三个库的未分页清单取数"
- §2.3 OK — 对照 §2.3、§2.4
- §2.4 OK — 对照 §2.4、§2.5
- §2.5 RESOLVED — F-689014b79de7 — "切换页目录（把新页目录基址写入 CR3）后"
- §2.7 RESOLVED — F-380b9896fad8 — "两架构语义同一：先设栈、再跳转；实现差异见下表。"
- §2.8 OK — 对照 §2.8、§2.7

## Probes
- 可删句: §2.7 末句「表中入口寄存器与换栈指令各异，语义同一。」与表前一句重复，可删。
- 结构判定: Ch1 理论骨架（四时刻 + J1–J4）与 Ch2 的 C 源逐节落地对称，两章小结齐备，符合 Ch1/Ch2 章型分工。
- 回读: §2.5 第一重后果段在「假设栈在低半」与「真实路径」之间切换，第一遍容易读成真实结论，需要回读。
- 未读懂处: §2.4 中 `pg_identity` 掩码比较的「保守取整」方向，虽给了 0x2001000 的例子，仍需对照 `vm.h` 的位定义才能完全确认。
- 取证腔: §2.1 对 `AT()` 与位置计数器的逐段推演偏取证，但它是 J1 平移一致结论的唯一依据，保留。

SUBAGENT WORK END
