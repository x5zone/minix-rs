<!-- wf5 {"body_sha": "73c642f891fd7b6a4bb6fc408ed2062d251dabef590e12d5a361b1f368b7b673", "commit": "03fe3d35af6f30d3663f664fa4693e02eb7b66af", "dispatch": "ses_wf501bootbodych119refere85a21605c2a3", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r19-f34c768a/artifact/body-ch12-20de77e6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r19-f34c768a/reference.prompt.md": 1.0}, "role": "reference", "round": "r19", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.2 — 不变量表只有 I3 行给代码落点，I1/I2/I4 从定义查代码要再经 §2.3 回跳 — 表下补一行路由「I1→§2.0，I2/I3/I4→§2.1」 — 依据: outline-ch12:§1.2

## Verdicts
- §1 OK — outline-ch12:§构件声明、fact:fact#F1
- §1.0 OK — outline-ch12:§1.0、fact:fact#F2
- §1.1 OK — outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — outline-ch12:§1.2、fact:fact#F2
- §1.3 OK — outline-ch12:§1.3、fact:fact#F1、fact:fact#F3
- §1.4 OK — outline-ch12:§1.4、fact:fact#F1
- §2 OK — outline-ch12:§构件声明、fact:fact#F1
- §2.0 OK — outline-ch12:§2.0、fact:fact#F1
- §2.1 OK — outline-ch12:§2.1、fact:fact#F2
- §2.2 OK — outline-ch12:§2.2、fact:fact#F5
- §2.3 OK — outline-ch12:§2.3、fact:fact#F2

## Probes
- 缺数字: §2.1 `get_board_id_by_name` 只给 `strncmp(..., 40)` 的字段上限，未给 `board_id2name` 表项数；查全表要另开 `minix3/minix/include/minix/board.h`
- 回读: §1.3 的「发送侧」定义在 §1.2 首段；§2.1 按 I4→I2→I3 展开，与 §1.2 定义序不同，定位 I 编号需回 §1.2 表
- 结构判定: §1.2 定义、§1.4 概念自检、§2.2 字段、§2.3 代码清单四表分工清楚；抽查 `param_buf`、`boot_procs`、`cstart` 均一站可答
- 可删句: 无明显可删；§2.2 的「不是全集」与 §1.1 的「全集见 param.h」各守一处边界，保留

SUBAGENT WORK END
