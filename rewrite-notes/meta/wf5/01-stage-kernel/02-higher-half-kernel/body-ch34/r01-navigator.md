<!-- wf5 {"body_sha": "df4a00b091bcf40c52c6f04be4c9a134dfe78785aded73ed104695c69891003f", "commit": "fce5ba42c3ba59f82bdf40e81f3972fe7bef874a", "dispatch": "ses_wf502highebodych301naviga691f4a6d1032", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r01-a8a74c30/artifact/body-ch34-29bf813c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r01-a8a74c30/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "df744ef5ad3eed17d13eb2edfb86a4a16939ec2f1c3871287a61d73c6ad045a6"}} -->
## Findings
- [P2] §3.0 — 本章导读只有问题入口与阅读基础，没有八节的路线或分组，读者从开头建立不起本章地图。 — 照 §1.0 的写法补一行路线：§3.1→§3.2→§3.3→§3.4→§3.5→§3.6→§3.7→§3.8（可按 J1/J2/J3-J4 分组）。 — 依据: outline-ch34:§本质 / 大纲原则, code:§Ch2. 四条不变量
- [P3] §3.0 — 问题入口里的“两份页目录与借槽机制”全篇只出现这一次，既无解释也无后文。 — 用一句括注解释“借槽”，或删掉该短语、只说“C 的页目录布局”。
- [P3] §3.1 — “direct leg”在这里首次出现并反复使用，但词义要到 §4.4 的对照表才有（“direct leg（RISC-V 自引导）”）。 — 首次出现处加半句注解（direct leg＝自引导直核腿，resume leg＝v1 接收腿）。
- [P3] §3.2 — D2-01 的“未检查加法”说明在同一节出现两次（迭代器代码前一段与代码后一段），措辞几乎相同。 — 保留代码后那段（含调用方必须短路的语义），删掉前一处。
- [P3] §3.4 — “（2.6 已贴）”指向不存在的 §2.6：本篇 §2 只有 2.0–2.5、2.7、2.8。 — 改指 §2.4（pg_mapkernel 的 961 与循环、BIGPAGE 位都在那里）。 — 依据: fact:fact#F1
- [P3] §3.5 — “（§2.2 的 961 与循环步进）”指错：§2.2 讲 ELF 程序头；961 与 4MB 向上取整都在 §2.4（本篇 §2.2A 也把下标 961 的推导指到 §2.4）。 — 把引用改成 §2.4。 — 依据: fact:fact#F1
- [P3] §失败现场： — 这是一个带冒号、没有对象的 H3 标题（目录里只有“失败现场：”），而 §4 的同类内容是普通段落“失败现场如下：”。 — 改成普通段落，或给标题一个对象（如“失败现场：链接形态错配”）。
- [P3] §4.3 — 正文说“按六条交代……第六条的分片规则”，但六条是无编号的列表项，读者无法确定“第六条”是哪一条。 — 给六条加 (1)–(6) 编号，或把“第六条”改成“最后一条”。 — 依据: outline-ch34:§4.3/4.4 建根与成对跳转
- [P3] §4.5 — “本节只把装载、建根、跳转三步接起来”在开头两处重复（第一段末尾与紧接着的下一段）。 — 删掉一处，保留带“§3.1 的登记表是权威”的那句。 — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照
- [P3] §4.6 — 对照表按 C 机制列五行，没有一条 C 启动顺序的总览（multiboot_init→pre_init→kmain），读者在章末拼不出时间轴。 — 表后补一句顺序对照（映射先于开分页，带 §2.3/§2.4 锚点）。 — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F3

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单
- §3.0 OPEN — 依据: outline-ch34:§本质 / 大纲原则, code:§Ch2. 四条不变量
- §3.1 OK — outline-ch34:§3.1, code:§Ch3. 决策清单
- §3.2 OK — outline-ch34:§3.2, code:§Ch3. 决策清单
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch2. 四条不变量
- §3.6 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单
- §3.8 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §失败现场： OK — outline-ch34:§构件声明
- §4 OK — outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.0 OK — outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1
- §4.2 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.4 OK — outline-ch34:§4.3/4.4 建根与成对跳转, fact:fact#F3
- §4.5 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F3

## Probes
- 跳读点: §4.4 的三架构指令对照表（切栈/对齐/终止槽/清帧指针/取址/屏障/跳转/参数寄存器）——读完三段 asm 后可只按此表回查，不必重读逐条解释。
- 结构判定: 节序可跳读：§3.1–§3.8 各节自洽、只在 §3.1 的形态表与 §3.6/§4.3 处互指；§4.1–§4.6 按装载→建根→跳转→全路径→C 对照线性推进。

SUBAGENT WORK END
