<!-- wf5 {"body_sha": "ff46367f9fac3531a385e4d459c6f2e3cff86733307866b5a77b914ca26a5c14", "commit": "f11c46ab9f6f6b2ab73559384b1c5be1f573c57b", "dispatch": "ses_wf501bootbodych126refere69a40f0007d7", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r26-82a6c787/artifact/body-ch12-fb1e2ee6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r26-82a6c787/reference.prompt.md": 1.0}, "role": "reference", "round": "r26", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.0 — 「构造侧」在 §1.2 才给出定义却先用于本节，随机打开 §1.0 的读者要向前跳一次才能确认词义。 — 首次出现处加括注（产生引导数据的一侧，§1.2 展开）。 — 依据: §1.0, §1.2

## Verdicts
- §1 OK — 对照 outline-ch12:§本质 / 大纲原则、outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 对照 outline-ch12:§1.0、fact:pre
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.2、fact:fact#F2
- §1.3 OK — 对照 outline-ch12:§1.3、fact:fact#F3
- §1.4 OK — 对照 outline-ch12:§1.4、outline-ch12:§1.3
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）、fact:fact#F2
- §2.0 OK — 对照 outline-ch12:§2.0、fact:fact#F1
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F2
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F5
- §2.3 OK — 对照 outline-ch12:§2.3、fact:fact#F2

## Probes
- 缺数字: §2.2 字段表未给每行字段的 param.h 符号锚点，单字段查证需用本节末尾的整文件链接再全文搜索。
- 回读: §1.0 的「构造侧」先于 §1.2 的定义出现，随机打开 §1.0 需向前跳一次（见 Findings 的 P3）。
- 结构判定: §1.1–§2.3 各节首句均交代本节问题与回指，随机打开可在一次跳转内定位答案；无必须回读整章的节。

SUBAGENT WORK END
