<!-- wf5 {"body_sha": "1de951ed77bf47ed67bcdffde50d6ca39550dbcb5d74f7f14adf1f0a01f74c3a", "commit": "842153abab6dc41a30e228d40a8e3a0f4b8406ae", "dispatch": "ses_wf501bootbodych118navigaf188c84c54a4", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r18-0bf88865/artifact/body-ch12-ace7c973.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r18-0bf88865/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r18", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.0 — 范围段把「下游边界」同时说成停在 `kmain` 的接收段和 `cstart`，读者无法判断 §2.1 的 I3 是否属于本篇 — 删去「停在 `kmain` 的接收段」，改为「下游边界是 `cstart`（只核对复制之后的顺序）」 — 依据: outline-ch12:§1.0, outline-ch12:§2.1
- [P3] §2.2 — 「表中 I1 为…」在字段表尚未出现时提前指称「表中」，读者要往后找指代对象 — 改为「下表 I1 为…」或把该句移到表格说明之后 — 依据: outline-ch12:§2.2

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§构件声明, outline-ch12:§Ch1 大纲（理论）
- §1.0 OPEN — 依据: outline-ch12:§1.0, outline-ch12:§2.1
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F3
- §1.4 OK — outline-ch12:§1.4, outline-ch12:§构件声明
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, outline-ch12:§构件声明
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, outline-ch12:§构件声明

## Probes
- 跳读点: §1.4/§2.3 — 两处是章末自检表（概念自检与代码清单），首读可先走 §1.0–§1.3、§2.0–§2.2，回头再用它们核对。
- 章节地图: 标题的「三个接收对象 / 四条不变量 / 多条构造路径」与 §1.0–§1.3、§2.0–§2.3 逐节对应，首段和每节首句足以建立地图。
- 孤儿概念: 未发现悬空概念；`mbi`、`bootstrap_*`、`BKL_LOCK`、`proc_init` 都在首次出现处一句定义并指到归属篇。
- 章末结论: Ch1/Ch2 的小结都收束到「三对象窗口 + 四条不变量的代码形态」，并明确把发送侧交给 Ch3，结论清楚。
- 节序: §2.1 明说按 `kmain` 代码顺序 I4→I2→I3，与 §1.2 定义序不同；§1.4/§2.3 标为章末自检，跳读路径成立。

SUBAGENT WORK END
