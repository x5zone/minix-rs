<!-- wf5 {"body_sha": "d84fa9a22a3332f81177c9d934b2b82b1d8eb741861116eee474886f4a550f9a", "commit": "0b8f20ba559f6bd319b32fc0e05d3c1e8b71870c", "dispatch": "ses_wf501bootbodych109navigaeb5fc1e20203", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r09-491fbf9c/artifact/body-ch12-1f9a7801.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r09-491fbf9c/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r09", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.4 — 自检表「缺项」行的自检问题问「缺哪一项时交接不成立？」，答案要点却写「缺项：无（本表所列对象、不变量与路径均齐）」，问的是交接失败条件、答的是表覆盖情况，读者自检时会对不上。 — 把该行自检问题改为「本表是否缺行？」（答案保持「缺项：无」），与表后「末行缺项是元信息」的说明对齐。 — 依据: outline-ch12:§1.4

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§Ch1 大纲（理论）
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F3
- §1.4 OK — outline-ch12:§1.4, outline-ch12:§构件声明
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F2

## Probes
- 跳读点: §2.2 — 主线只需 §2.0 的两次复制与 §2.1 的 I4→I2→I3 三步；§2.2 的 `kinfo_t` 字段表是回查字段来源的核对面，可在第二遍或查字段时再读。
- 结构判定: 标题的三个关键词与 §1.1/§1.2/§1.3 一一对应；§1.4 与 §2.3 两张自检表用「回指小节/出处节」闭合，Ch1/Ch2 的章末小结都能独立读懂。
- 回读: §1.3 的 riscv64 示意行与 §1.4 的对应行互相指路；§2.2 表末把未列字段分派到 02/03/06/08 篇，未发现孤儿概念。

SUBAGENT WORK END
