<!-- wf5 {"body_sha": "c2c922a7a652264b045af6c18df5bcf7b6aebc7fec787a075ccef44f3def5b29", "commit": "eae1d3cf2c050f84b4a926822e0795a34b2e17bb", "dispatch": "ses_wf501bootbodych302referea2aed93203ba", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r02-6a519c85/artifact/body-ch34-d3a8ec43.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r02-6a519c85/reference.prompt.md": 1.0}, "role": "reference", "round": "r02", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "601c4a3bc94323beae1d5763c532457b75efb85195bd311433c0c4ad535ee128", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "eb4b2605e1fb713319143ac5f8d97f3abdad2ed294665d0a3674f2036e4b8522"}} -->
## Findings
- [P3] §3.1 — §3.1.1 现状表写「切换结果与旧方案收口见 §3.2 的收口记录」，但 §3.2 的对应块已改名为「交接形状（现状口径）」，按该指针查不到「收口记录」。 — 把指针改为「§3.2 的交接形状（现状口径）」。 — 依据: outline-ch34:§3.1, code:§Ch4. 衔接声明
- [P3] §3.2 — §3.2.2 讲 `KinfoStruct` 的 32 B 载荷时没有锚点，邻近的 `kerninfo.rs` 链接指向另一个文件，读者按类型名查不到定义。 — 在 §3.2.2 首次提到 `KinfoStruct` 处补 `[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs)`。 — 依据: outline-ch34:§3.2, code:§Ch3. 决策清单
- [P3] §3.3 — 本章唯一保留的 P 编号「P-6-B」在正文没有定义，读者按 ID 无处可查（同句已把语义写全）。 — 删去括注「（P-6-B）」，保留现有语义描述。 — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- [P3] §3.3 — 段末「三架构实现各异…语义同一」与下一行「三架构: §3.3 …」把同一三架构结论和同义 `[ARCH]` 标签在相邻两段重复，条目还自指本节号。 — 保留段落里的完整 `[ARCH]` 标签，删去条目中重复的标签与「§3.3 」自指。 — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- [P3] §4.2 — 大纲点名的配对循环 `pair_and_classify` 在本章只以代码字体出现，没有 `[symbol](path)` 锚点，查「分类+EBS」代码时跳不到 `ebs_pair.rs`。 — 在 §4.1 助手释义或 §4.2 动作 8 首次提到处补 `[pair_and_classify](os/boot-shim/src/ebs_pair.rs)`。 — 依据: outline-ch34:§4.2, code:§Ch4. 衔接声明

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch1. 核心抽象
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OK — outline-ch34:§3.2, code:§Ch3. 决策清单
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 RESOLVED — F-f037f62517a4 — "bump 区间按 01 的交接约定续接，不归设计侧 I3"
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 RESOLVED — F-5f1a50ee7726 — "riscv64 UEFI shim 是五条之外的未接线路径"
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 OK — outline-ch34:§4.3, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — outline-ch34:§4.5, code:§Ch1. 核心抽象
- §4.6 OK — outline-ch34:§4.6, code:§Ch4. 衔接声明
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 缺数字: §4.2 动作 3 只写函数名，不给 `BOOT_PT_BUMP_PAGES` 的 1024（直核 256）页预算，查数要回 §4.1 末段。
- 回读: §4.4 的 `land_and_store` 同址跳过要配 §4.5 的 store 表才完整，随机查 §4.4 需前跳一节。
- 结构判定: 抽查 §3.3、§4.2、§4.6 的数值与门链都能在一节内定位；§3.6 与 §4.1 的路径表可互查。

SUBAGENT WORK END
