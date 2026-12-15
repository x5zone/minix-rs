<!-- wf5 {"body_sha": "dc4b40ccf6ce4312457325d63668e78bab11b5361de10abd08fd63e01928df2b", "commit": "89a4bd4d4b8043bb29695dfa0bae03a458cc6b73", "dispatch": "ses_wf501bootbodych321referef39098bee882", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r21-086f4516/artifact/body-ch34-df717afb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r21-086f4516/reference.prompt.md": 1.0}, "role": "reference", "round": "r21", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "6c4e8ea4b6966d420d5131c9449ff4317bd513425e93382c6a68ff809e55fcce"}} -->
## Findings
- [P3] §3.2 — `WIRE_END = 7872` 与 `WIRE_SOURCES_END = 29184` 并列出现，却没有一句说明前者只是 sources 分区起点，读者会把 `WIRE_END` 当成整个 wire 的末尾。 — 补一句「`WIRE_END` 是固定分区末尾（sources 起点），`WIRE_SOURCES_END` 才是 wire 总末尾」。 — 依据: outline-ch34:§3.2
- [P3] §4.7 — 对照表的锚点不一致：`pg_alloc_page` 一行两侧都没有链接，`alloc_pagetable`/`pg_map` 的 C 侧只有名字，而同表其余行 C 侧都有链接，参考查阅时这几行跳不到源码。 — 每行至少补一个 `[symbol](path)` 锚点，或统一去掉链接并在表前说明理由。 — 依据: outline-ch34:§4.7

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F4
- §3.2 OK — 对照 outline-ch34:§3.2、code:§Ch1. 核心抽象
- §3.3 OK — 对照 outline-ch34:§3.3、fact:fact#F5
- §3.4 OK — 对照 outline-ch34:§3.4
- §3.5 OK — 对照 outline-ch34:§3.5
- §3.6 OK — 对照 outline-ch34:§3.6
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1
- §4.2 OK — 对照 outline-ch34:§4.2
- §4.3 OK — 对照 outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — 对照 outline-ch34:§4.4
- §4.5 OK — 对照 outline-ch34:§4.5
- §4.6 OK — 对照 outline-ch34:§4.6
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1
- §4.8 OK — 对照 outline-ch34:§4.8
- §4.9 OK — 对照 outline-ch34:§4.9

## Probes
- 缺数字: §3.2 的 `WIRE_END = 7872` 只给数值，没有一句界定它到哪一段；与 `WIRE_SOURCES_END = 29184` 并列时，哪个是 wire 总末尾要靠 3584 B 的余量反推。
- 回读: §4.6 的 `medany` 执行位置段要先回读 §4.1 的接收链与 §3.4.1 的 LMA/VMA 说明才顺；§4.4 的 `kern_stack_top` 三条语义同样依赖 §3.4.1 的链接布局段。

SUBAGENT WORK END
