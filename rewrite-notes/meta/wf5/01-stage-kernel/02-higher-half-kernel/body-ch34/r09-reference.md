<!-- wf5 {"body_sha": "999b0314a69d706b4056521d67f20aea6e3e98360fdd921c49c73ccb39650d68", "commit": "81094fc18c2c309c4e9c4bc0c5ed34a960f64c80", "dispatch": "ses_wf502highebodych309refere8fab1a7fe888", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r09-3d705fd3/artifact/body-ch34-eaa9b57c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r09-3d705fd3/reference.prompt.md": 1.0}, "role": "reference", "round": "r09", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §3.0 — 缩写表未收正文反复使用的 `DM`（Direct Map）：它在 §3.1 首段就以「建 DM」出现，全称要到 §3.6 才写出，参考查表在此落空。 — 最小修法：在 §3.0 缩写表补一行 `DM`（含义「内核 Direct Map」，定义节 §3.6/§4.5），或在 §3.1 首处写全称。 — 依据: §3.0, §3.1
- [P3] §3.7 — 正文用「栈顶不再是形参」「删除形参的动机」「形参与断言可能不一致的那处缺口已经消掉」讲旧签名的改版史，读者没见过带形参的旧接口，无法对号。 — 最小修法：改成现状契约句（如「栈顶只从 `kinfo.kern_stack_top()` 派生，避免第二个来源与 `kinfo` 不一致」），删去删除/消掉的叙述。 — 依据: §3.7, code:§Ch3. 决策清单
- [P3] §术语 — 大纲「术语候选」点名的「跨距收口」没有进 §3 章末术语；表内只有三种形态、`SegmentIter`、`kern_stack_top`、自举根、成对跳转，参考读者按术语表查不到这个主线词。 — 最小修法：§3 术语补一条「跨距收口：用 2 MiB 对齐收住镜像跨距，使大页阶梯与栈顶对齐同时成立」。 — 依据: §术语, outline-ch34:§Ch3 大纲（Rust 设计决策）
- [P3] §4.3 — 「沿用 01 篇的 4.1节立的 Step 编号」是去掉空格后的残句，数字与「节」粘连且缺「所」，读起来像断句。 — 最小修法：改为「沿用 01 篇 4.1 节所立的 Step 编号」，同段「6.1节」一并补空格。 — 依据: §4.3, outline-ch34:§4.3/4.4 建根与成对跳转
缺数字: §4.3 — `BOOT_WINDOW_FLOOR` 只说保证最少窗口数，未给出具体数值，参考读者无法复算它与 180 容量的余量。

## Verdicts
- §3 OK — 依据: §3, outline-ch34:§Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单
- §3.0 OK — 依据: §3.0, outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.1 OK — 依据: §3.1, outline-ch34:§3.1, code:§Ch1. 核心抽象, fact:fact#F1
- §3.2 OK — 依据: §3.2, outline-ch34:§3.2, code:§Ch3. 决策清单, fact:fact#F4
- §3.3 OK — 依据: §3.3, outline-ch34:§3.3, fact:fact#F3
- §3.4 OK — 依据: §3.4, outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — 依据: §3.5, outline-ch34:§3.5, code:§Ch2. 四条不变量, fact:fact#F1
- §3.6 OK — 依据: §3.6, outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 OK — 依据: §3.7, outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单
- §3.8 OK — 依据: §3.8, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — 依据: §失败现场：, outline-ch34:§3.1
- §小结 OK — 依据: §小结, outline-ch34:§Ch3 大纲（Rust 设计决策）
- §术语 OK — 依据: §术语, outline-ch34:§本质 / 大纲原则, outline-ch34:§Ch3 大纲（Rust 设计决策）
- §4 OK — 依据: §4, outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.0 OK — 依据: §4.0, outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — 依据: §4.1, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, code:§Ch2. 四条不变量
- §4.2 OK — 依据: §4.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — 依据: §4.3, outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.4 OK — 依据: §4.4, outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch3. 决策清单
- §4.5 OK — 依据: §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F3
- §4.6 OK — 依据: §4.6, outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F1, fact:fact#F3
- §小结 OK — 依据: §小结, outline-ch34:§Ch4 大纲（实现详解）
- §术语 OK — 依据: §术语, outline-ch34:§Ch4 大纲（实现详解）

## Probes
- 结构判定: 八节设计加失败现场、小结、术语，四节实现加状态表和 C 对照，查 J1–J4 与 Step 1–3 都能在两跳内定位到表或代码块。
- 回读: §4.3 的 Step 2b/2c 要先回 §3.6 的建表次序表；§4.4 的 riscv64 delta 要先回 §3.1 的三形态表，属预期的跨章设计→实现回读。
- 缺数字: §4.3 的 `BOOT_WINDOW_FLOOR` 未给数值，180 个窗口的容量余量无法复算。
- 查表: §3.0 缩写表查得到 wire、delta、L0–L10、LMA/VMA，但查不到 `DM`；翻到 §3.6 才见到 Direct Map 全称。
SUBAGENT WORK END
