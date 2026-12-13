<!-- wf5 {"body_sha": "03e66293fa38e6b43bca3a5fe98029dd72ed321094805449dd5ea1be2a17d5a5", "commit": "60fea1d2da4ab1e1947055cb938a63a038c8f26a", "dispatch": "ses_wf501bootoutline13editor297aa5a6813f", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r13-aefbbd5e/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r13", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §4.1 — 新增的 U-Boot 准备段挂在「教学要点」之后、「学会什么」没有对应条目，且 `install_dtb_ptr`/`install_boot_file_table` 的锚点写成 `uboot_main.rs`（该文件只有调用，定义在 `opensbi_helpers.rs`），读者按锚点核不到“装好指针/表地址”的实现 — 最小修法：把这段并入「讲什么」、在「学会什么」补一条（argv 解析→自建表→装指针→fail-closed），两个锚点改指 `os/boot-shim/src/opensbi_helpers.rs:install_dtb_ptr` 与 `:install_boot_file_table` — 依据: §4.1, §构件声明
- [P3] §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 — 「失败覆盖」的边界句先说“不是 Ch3.8 的不变量对照”，紧接着又让验证覆盖回指“§3.8 的四类反例”，两个回指混在一句里，读者分不清验证覆盖与失败形态各去哪里 — 最小修法：拆成两句，验证覆盖回指设计 Ch4 衔接声明，失败形态回指 §3.8 的四类反例 — 依据: §4.3A, §3.8

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §本质 / 大纲原则, §构件声明
- §构件声明 OK — §构件声明, §01-boot-shim-bootstrap — Ch3&&Ch4 大纲
- §Ch3 大纲（设计决策） OK — §Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — §3.1, fact:fact#F4
- §3.2 OK — §3.2, fact:fact#F1
- §3.3 OK — §3.3, code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — §3.4, code:§Ch2. 四条不变量
- §3.5 OK — §3.5, code:§Ch3. 决策清单
- §3.6 OK — §3.6, fact:fact#F3
- §3.7 OK — §3.7, code:§Ch2. 四条不变量
- §3.8 OK — §3.8, code:§Ch2. 四条不变量, fact:fact#F2
- §Ch4 大纲（实现） OK — §Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.2 OK — §4.2, code:§Ch4. 衔接声明
- §4.3 OK — §4.3, code:§Ch3. 决策清单
- §4.4 OK — §4.4, code:§Ch1. 核心抽象
- §4.5 OK — §4.5, code:§Ch2. 四条不变量
- §4.6 OK — §4.6, §3.4
- §4.7 OK — §4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — §4.8, code:§Ch4. 衔接声明
- §4.9 OK — §4.9, §4.7, §4.8
- §审查 OK — §审查, §构件声明
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 RESOLVED — F-a129d4c3a921 — "失败形态回指 §3.8"
- §4.1 RESOLVED — F-d05724c10488 — "`uboot_main` 先 `parse_hex_arg` 解析 argv，再 `build_shim_table` 自建 MNXBOOT1 表"
- §4.1 OPEN — 依据: §4.1, §构件声明

## Probes
- 结构冗余: §3.5/§4.3 都计划对照 `UefiFileLoader` 与 `UbootFileLoader`；§4.3 已声明层选择归 §3.5、本节只考代码差异，正文写作时同一对照只讲一次。
- 最强结构风险: §Ch4 章首表、§4.1 调用链与 §4.2–§4.3A 动作序列三层讲同一批路径；仍成立因为 §4.1 被声明为调用链唯一权威、章首表只作索引、各节细节边界明确（§4.2 动作、§4.3 取件、§4.3A 直核准备）。

SUBAGENT WORK END
