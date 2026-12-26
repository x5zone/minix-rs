<!-- wf5 {"body_sha": "89c803a02881672b8bed5d9917e0e45e45026318f0ed3f363b7e2baba3638a83", "commit": "4ed031f750ffacfce34066d0f897e39391422a65", "dispatch": "ses_wf502highebodych608naviga3624467b5dd4", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r08-64a54acf/artifact/body-ch6-7cfa8669.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r08-64a54acf/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r08", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch6", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "outline-ch6": "3cae697da05f327e2c0ecdc35b38917dcd8cf19b3b1ef720b6fc1a074194df49"}} -->
## Findings
- [P3] §6.0 — 「阅读本节前需要以下基础」里的「四个时刻、J1–J4 与测试证据边界」全章仅此一见且只给「第 1–5 章」的章号范围、没有落点指路，跳读进入的读者无从定位这些前置概念的定义 — 最小修法：在该条后补上小节指路（四个时刻见 §1.1、J1–J4 见 §1.2、测试证据边界见 §5.0/§5.4） — 依据: §6.0, outline-ch6:§Ch6 大纲（诊断）

## Verdicts
- §6 OK — §6, outline-ch6:§构件声明, outline-ch6:§本质 / 大纲原则
- §6.0 OK — §6.0, outline-ch6:§Ch6 大纲（诊断）, outline-ch6:§构件声明
- §6.1 OK — §6.1, outline-ch6:§6.1, code:§Ch2. 四条不变量
- §6.2 OK — §6.2, outline-ch6:§6.2, code:§Ch4. 衔接声明
- §小结 OK — §小结, outline-ch6:§构件声明, outline-ch6:§Ch6 大纲（诊断）
- §术语 OK — §术语, outline-ch6:§构件声明, outline-ch6:§Ch6 大纲（诊断）

## Probes
- 跳读点: §6.1 的三列表格可按症状行直接跳读，「三个故障时刻」的分辨紧接表后单独成段，读完该段即可转入 §6.2 相应命令组。

SUBAGENT WORK END
