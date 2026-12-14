<!-- wf5 {"body_sha": "ad083e0256338a7767af2340fab3add6ccf8753724d8c80a1ba0de90491608a0", "commit": "5bf9e8229d865b83f684192b786461c1e5d69217", "dispatch": "ses_wf501bootoutline31editor2664736ad77f", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r31-9c142048/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r31", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §4.1 — 结构不对称：U-Boot shim 的准备段动作序列（`parse_hex_arg` → `install_dtb_ptr` → `build_shim_table` → `install_boot_file_table`，含 fail-closed 与截断告警）埋在「入口与调用链」节的长段末尾，而同类内容 UEFI 独占 §4.2、直核独占 §4.3A，读者按节标题找不到 U-Boot 的动作清单。最小修法：在章首表 U-Boot 行或 §4.1 教学要点加一句指路，或把该段升为与 §4.2 平行的 §4.2A。依据: §4.2, §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- [P3] §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 — 归属声明需并读：本节「失败覆盖」表与 §构件声明 Ch4「失败对照=无」、§审查「不变量失败对照只在 §3.8」字面冲突，正文需一句解释才自洽。最小修法：把表名改为「验证覆盖」，或在 §构件声明该格写明「无（§4.3A 的验证覆盖表只列验证手段，不是不变量失败对照）」。依据: §构件声明, §审查, §3.8
- [P3] §4.6 — 相邻节重复：`续上游标之前已完成成对校验` 这一限定条件已在 §3.7、Ch4 章首注与 §4.1 建立，本节第四次重复。最小修法：删去该句，改为「门序见 §3.7」。依据: §3.7, §4.1

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — §本质 / 大纲原则, §构件声明, code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §本质 / 大纲原则 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §构件声明 OK — §本质 / 大纲原则, §3.8, §4.9
- §Ch3 大纲（设计决策） OK — code:§Ch3. 决策清单, §3.2, §3.8
- §3.1 OK — fact:fact#F4, code:§Ch4. 衔接声明
- §3.2 OK — fact:fact#F1, code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.3 OK — fact:fact#F5, code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.4 OK — code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.5 OK — code:§Ch3. 决策清单
- §3.6 OK — fact:fact#F3, fact:fact#F4, code:§Ch3. 决策清单
- §3.7 OK — code:§Ch2. 四条不变量
- §3.8 OK — code:§Ch2. 四条不变量, §3.7
- §Ch4 大纲（实现） OK — code:§Ch4. 衔接声明, §4.1, §4.9
- §4.1 OK — §4.2, §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.2 OK — §3.1, §3.7, §4.6
- §4.3 OK — §3.5, §3.2
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — §3.6, §3.8, §4.6
- §4.4 OK — §3.2, §4.5, code:§Ch4. 衔接声明
- §4.5 OK — §4.4, §4.9
- §4.6 OK — §3.4, §4.1
- §4.7 OK — fact:fact#F1, fact:fact#F2, fact:fact#F5, code:§Ch4. 衔接声明
- §4.8 OK — §4.1, code:§Ch4. 衔接声明
- §4.9 OK — §4.7, §3.8
- §审查 OK — §构件声明, §3.3, §3.6, §4.3, §4.5

## Probes
- 结构冗余: §Ch4 章首表与 §4.1/§4.2 的 UEFI 行重复同一发送序列；表作索引、正文作展开，暂可接受，再复述即成三层。
- 最强结构风险: §3.3 一节承载两张表、覆盖审计、权威过滤与地址域多组概念；仍成立，因为 §3.3 教学要点给了「两表语义 → 来源对账 → id 身份 → authority 三来源」的执行顺序，且 §3.3 学会什么逐项可检查。
- 结构判定: Ch3 章内顺序（协议 → 类型/台账 → 内存表 → 换手 → 取件 → 路径 → 门链 → 失败对照）与 Ch4 章内顺序（总表/入口链 → 发送侧 → 接收侧 → C 对照 → 边界）都沿依赖方向展开，无相邻节整节重叠。
- 回读: §4.3A「失败覆盖」与 §构件声明「失败对照=无」需并读才不冲突，已记 [P3]。

SUBAGENT WORK END
