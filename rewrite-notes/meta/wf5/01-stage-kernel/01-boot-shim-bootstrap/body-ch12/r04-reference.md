<!-- wf5 {"body_sha": "51489d1b6c755cecb339ee593ae4ef706efafb85e54625ae5aaa5fa2784582a5", "commit": "7546e514e0abfbbec1a50181a539bf8892884dac", "dispatch": "ses_wf501bootbodych104refered7e91e4aed5b", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r04-07a1dbe1/artifact/body-ch12-08053470.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r04-07a1dbe1/reference.prompt.md": 1.0}, "role": "reference", "round": "r04", "rules": "5c1fcd6749d0d48e", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
（无）

## Verdicts
- §1 OK — §1, §1.0, outline-ch12:§本质 / 大纲原则
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — §1.2, outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — §1.3, outline-ch12:§1.3, fact:fact#F3
- §1.4 OK — §1.4, outline-ch12:§1.4
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 实现）
- §2.0 OK — §2.0, outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — §2.3, outline-ch12:§2.3

## Probes
- 缺数字: §1.3 — 构造路径总数未在本篇给出，正文写「完整身份与数量由 Ch3 §3.6 锚定」；读者问「到底几条」应答「见 Ch3」，本篇三条仅作对照，非总数结论。
- 回读: §2.2 — 字段表以 I1/I2/I4 作判据，判据定义落在 §1.2；正文已给「字段若不按 §1.2 的 I1/I2/I4 投影到达」指针，跳读至此需回看 §1.2 才能确认判据含义。
- 结构判定: Ch1 §1.4 自检表带「回指小节」列、Ch2 §2.3 清单带「出处节」列；随机打开任一小节，答案在表内或一跳可达，未发现必须回读多节才能回答的位置。
- 速查: §1.2 四条不变量表与 §2.1 三步表各自完整（名称/判据/破坏形态、步骤/动作/兑现）；§2.2 字段表末行 BOARDVARNAME 的符号链明指 §2.1，无悬空速查项。
- 实现各异语义同一: §1.3 以加粗「实现各异」「语义同一」分别定调，并声明 I1–I4 对每条路径同一适用，riscv64 行标「示意」，符合全书总纲。

SUBAGENT WORK END
