<!-- wf5 {"body_sha": "f3a929d1b2cc9baac9a032b41e0ea0816655a170a87c13d2150dfe33f886c584", "commit": "4e5608b8807fb8e387274206fd77ed98d2e46cd3", "dispatch": "ses_wf501bootbodych120refere8742fc6d6e8d", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r20-e81abc55/artifact/body-ch12-6014654b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r20-e81abc55/reference.prompt.md": 1.0}, "role": "reference", "round": "r20", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
（无）

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、§1.0、§1.1、§1.2、§1.3、§1.4、fact:fact#F1
- §1.0 OK — 对照 outline-ch12:§1.0、fact:fact#F3
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.2、fact:fact#F2
- §1.3 OK — 对照 outline-ch12:§1.3、fact:fact#F3
- §1.4 OK — 对照 outline-ch12:§1.4、fact:fact#F1
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）、§2.0、§2.1、§2.2、§2.3、fact:fact#F1
- §2.0 OK — 对照 outline-ch12:§2.0、fact:fact#F1
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F2
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F5
- §2.3 OK — 对照 outline-ch12:§2.3、fact:fact#F1、fact:fact#F2

## Probes
- 缺数字: §2.1 的 `machine.board_id` 括注只说「`machine` 是 `.usermapped` 的机器信息全局」，未给锚点；查它的定义要在全库搜索（该全局定义在 usermapped_data.c）。
- 回读: 独立打开 §2.0–§2.2 时，I1–I4 的完整定义只在 §1.2；§2.1 用短名、§2.2 重述 I1/I2/I4 一行，实际回跳一次即可，成本可接受。
- 结构判定: §1.2、§1.3、§1.4、§2.1、§2.2、§2.3 六张表分别覆盖不变量、构造路径、概念自检、执行序、字段与代码清单；抽查 I2、第二次 `memcpy`、`BOARDVARNAME`、`boot_procs` 来源，均在 ≤2 跳内命中。

SUBAGENT WORK END
