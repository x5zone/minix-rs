<!-- wf5 {"body_sha": "0022d23e16d4f965f76bc9745142a160ae2f5a9037c76ae104c4e17f9f4d41f8", "commit": "d84ef11461282930af10f164b8a6343f3113ce69", "dispatch": "ses_wf501bootoutline37reader02a84ccea416", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r37-f5207010/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r37", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 — 首段用「失败覆盖按验证覆盖使用」并与构件声明/§审查对账来解释标题，是流程自辩且引用了正文不会出现的 meta 节，读者拿到的是规则说明而不是内容 — 最小修法：标题改为「验证覆盖」，删去对账句，只留「本节列验证手段；不变量失败对照见 §3.8」 — 依据: §4.3A, §构件声明, §3.8
- [P2] §4.4 发送视图与接收构造 — 学会什么要求解释「一次结构拷贝为什么不够」，但讲什么没有给出这个反例、也没有说明它指哪次拷贝，读者无法从本节内容回答 — 最小修法：在讲什么补一句失败形态（只拷结构体时切片仍指发送侧背衬，故必须落 `.bss` 或深拷贝），或把学会什么改成已有内容 — 依据: §4.4, §Ch4 大纲（实现）
- [P3] §3.2 按值交接、字段台账与参数表 — §3.2.2 的学会什么要求「指出主表十条在 `GET_MONPARAMS` 上的可观察差异」，同一句又说 `cttyline`/`cttybaud` 两侧字节相同、差异在 `kinfo` 专用字段，十条里有一条并不在 `GET_MONPARAMS` 上可观察 — 最小修法：改为「指出十条各自的可观察面（九条在 `GET_MONPARAMS`，`cttyline`/`cttybaud` 在 `kinfo` 专用字段）」 — 依据: §3.2, code:§Ch3. 决策清单
- [P3] §3.4 bootstrap 区间与分配器换手 — 标题承诺 bootstrap 区间，首句却说它「已退场为字段名」，这是过程叙述且让标题与内容对不上（本节实际讲 bump 换手） — 最小修法：标题改为「bump 分配区间与分配器换手」，并删去「已退场」一句或改成一句事实说明 — 依据: §3.4, §3.2
- [P3] §3.7 所有权与校验门链 — 讲什么用一整段说明 `validate_view` 的分级职责，代码锚点却没有 `validate_view`，该断言无法按锚点核实 — 最小修法：锚点补 `os/libs/minix-boot/src/kernel_info.rs:validate_view`，或删去对该符号的展开 — 依据: §3.7, code:§Ch2. 四条不变量
- [P3] §4.1 入口与调用链 — 跨镜像链先使用「各 `.bss` store」，六个落地区的定义在 §4.5，本节没有前指（同段对 `store_kernel_info`/`establish_boot_dm` 都有前指） — 最小修法：首次出现处加「（六区见 §4.5）」 — 依据: §4.1, §4.5
- [P3] §4.3 取件、模块裁剪与装载分界 — `[ARCH: module length is trimmed to the last PT_LOAD file end; C reports the whole module file span]` 是整句英文，夹在中文大纲里与其他 `[ARCH]` 行的中文写法不一致 — 最小修法：译成中文（模块长度裁剪到最后一个 `PT_LOAD` 文件末端；C 报整个模块文件跨度） — 依据: §4.3, code:§Ch3. 决策清单

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §本质 / 大纲原则, §01-boot-shim-bootstrap — Ch3&&Ch4 大纲
- §构件声明 OK — §构件声明, §审查
- §Ch3 大纲（设计决策） OK — §Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — §3.1, fact:fact#F4
- §3.2 OK — §3.2, code:§Ch3. 决策清单
- §3.3 OK — §3.3, code:§Ch2. 四条不变量
- §3.4 OK — §3.4, §3.2
- §3.5 OK — §3.5, code:§Ch3. 决策清单
- §3.6 OK — §3.6, code:§Ch3. 决策清单
- §3.7 OK — §3.7, code:§Ch2. 四条不变量
- §3.8 OK — §3.8, code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — §Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — §4.1, code:§Ch4. 衔接声明
- §4.2 OK — §4.2, code:§Ch4. 衔接声明
- §4.3 OK — §4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OPEN — 依据: §4.3A, §构件声明, §3.8
- §4.4 OPEN — 依据: §4.4, §Ch4 大纲（实现）
- §4.5 OK — §4.5, code:§Ch1. 核心抽象
- §4.6 OK — §4.6, §3.4
- §4.7 OK — §4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — §4.8, code:§Ch4. 衔接声明
- §4.9 OK — §4.9, code:§Ch4. 衔接声明
- §审查 OK — §审查, §构件声明

## Probes
- 盲重建: 由本质与知识点清单重建的节序是「协议边界 → 类型/所有权 → 内存表与来源 → 参数表 → 取件与路径 → 分配器换手 → 门链 → 失败对照」，Ch4 是「入口链 → UEFI 九动作 → 取件/裁剪 → 直核准备 → 接收/落地区 → arena 换手 → C 对照 → DM 概念 → 归属」；参数表在我的重建里排在内存表之后，实际并入 §3.2，两者无依赖，不影响节序。
- 依赖边: Ch3.3 → Ch3.7（authority 与来源记录先于门链）；Ch3.2 → Ch3.7（所有权先于 D-I4）；Ch3.5 → Ch4.3（FileLoader 抽象先于实现）；Ch3.6 → Ch4.1（路径分组先于入口）；Ch3.4 → Ch4.6（换手约定先于落地）。
- 盲重建分歧: Ch4.5 → Ch4.1（六个 .bss 落地区在 §4.1 与 §4.4 已先使用，§4.5 才定义；§4.1 已记一条 P3 前指）。
- 大纲读者问句: 逐节看下来，唯一真正断在前面的问句是 §4.1/§4.4「各 .bss store 是什么」→ §4.5（已记 P3）；§3.1 的 BootStorage 与 §4.2 的 LMA 只是名词先出、语义后到，不影响本节理解。
- 越界清单: 无契约禁止的内容；未发现契约级漏项。Ch4 的 §4.3A 表按其内容属验证覆盖而不是不变量失败对照，但标题与元叙述要改（见 §4.3A 的 P2）。
- 结构判定: 总体可用；两个节级 P2（§4.3A、§4.4）要当轮改，其余为记录级。

SUBAGENT WORK END
