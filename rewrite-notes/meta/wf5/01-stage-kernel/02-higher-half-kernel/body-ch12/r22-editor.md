<!-- wf5 {"body_sha": "c854007386f085f6586cd735e8abd91dd11272c0dec5553dbea1b2a289954d33", "commit": "351c50ce550231f86747013a11cab34cfa7d517a", "dispatch": "ses_wf502highebodych122editord9ddfa4f0f3d", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r22-1e2e8234/artifact/body-ch12-51e5f132.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r22-1e2e8234/editor.prompt.md": 1.0}, "role": "editor", "round": "r22", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.3 — 第 4 条解码（`call kmain`）把位移公式、补码范围与 32 位回绕压进同一列表项，三段长文连读，读者在公式中途丢失主线。 — 先给结论（位移约 −256MB，靠 32 位回绕落回高半），再把公式推导、范围判定、回绕拆成三个短段或一张三行小表。 — 依据: outline-ch12:§2.3
- [P3] §2.0 — 「§2.7/§2.8 编号沿用上游大纲」把流程术语带进读者正文。 — 删去该括注后半句，只留「§2.6 不在本篇」。
- [P3] §2.4 — 末段连续两句都指向 §4.3，重复指路。 — 合并为一句「Rust 侧差异与可缓存安全性前提统一见 §4.3」。
- [P3] §2.5 — 结论段约 400 字一段，先给落点与 J2 结论，又中途转入「名字不是判据」。 — 在「名字上带 `__k_unpaged_` 字样」前分段。

## Verdicts
- §1 OK — 对照 outline-ch12:§本质 / 大纲原则、outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 对照 outline-ch12:§1.0
- §1.1 OK — 对照 outline-ch12:§1.1
- §1.2 OK — 对照 outline-ch12:§1.0、outline-ch12:§Ch1 大纲（理论）
- §1.3 OK — 对照 outline-ch12:§1.0、outline-ch12:§Ch1 大纲（理论）
- §1.4 OK — 对照 outline-ch12:§Ch1 大纲（理论）、outline-ch12:§1.2
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.3 OPEN — 依据: outline-ch12:§2.3
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F1
- §2.7 OK — 对照 outline-ch12:§2.7
- §2.8 OK — 对照 outline-ch12:§2.8

## Probes
- 可删句: §2.2 反事实段里的「见 §2.2」是节内自我指路，同段已把掩码关系讲完，可删。
- 结构判定: Ch1 用四时刻表与 J1–J4 完成本质建模；Ch2 用必要 C 代码逐项讲理论，未把 Ch1 的构件强加到 Ch2。
- 取证腔: §2.5 的证据表与 §2.1 的反例段最重；两处都服务结论，未另立 finding。
- 回读: §2.3 第 4 条解码与 §2.5 结论段各回读两次，其余段落一次通过。

SUBAGENT WORK END
