<!-- wf5 {"body_sha": "11a463709991c1799e35650a557bbd53d859872fdbeed57c9b5801b462ed6955", "commit": "cfe9c3331c9975b2729471d360726aff235089b9", "dispatch": "ses_wf502highebodych307refereb953726cbaea", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r07-33446dcf/artifact/body-ch34-27c58fad.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r07-33446dcf/reference.prompt.md": 1.0}, "role": "reference", "round": "r07", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §4.1 — 「引用它们的程序如果编译了、而符号不存在，链接期就失败」把条件写成「编译了」，但程序总会被编译，真正的条件是「引用了这些符号」，读者会以为这里在说另一种程序。最小修法：改为「引用它们的程序若符号不存在，链接期就失败」。 — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- [P3] §4.3 — 两处跨篇指针落空：「（承接 01 篇的 2.2 节）」的 01 篇 §2.2 讲构造侧与接收侧共同字段，不含入口栈对齐或 SSE；「（证据见 01 篇的 5.3节未闭环项）」的 01 篇 §5.3 是可补证明清单，且 01 篇全文没有 MTRR 相关项。最小修法：删去这两个括注，或把第一处改指真正讨论入口栈对齐的段落、第二处改指本节 `device_window_flags` 的编码说明。 — 依据: outline-ch34:§4.3/4.4 建根与成对跳转

## Verdicts
- §3 OK — §3、§3.0、outline-ch34:§本质 / 大纲原则、code:§Ch3. 决策清单
- §3.0 OK — §3.0、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.1 OK — §3.1、outline-ch34:§3.1、fact:fact#F1
- §3.2 OK — §3.2、outline-ch34:§3.2、fact:fact#F4
- §3.3 OK — §3.3、outline-ch34:§3.3、code:§Ch3. 决策清单
- §3.4 OK — §3.4、outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — §3.5、outline-ch34:§3.5、code:§Ch2. 四条不变量
- §3.6 OK — §3.6、outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.7 OK — §3.7、outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch3. 决策清单
- §3.8 OK — §3.8、outline-ch34:§3.6/3.7/3.8 映射与跳转契约、fact:fact#F3
- §失败现场： OK — 失败现场、outline-ch34:§构件声明、outline-ch34:§3.5
- §4 OK — §4、outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明
- §4.0 OK — §4.0、outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — §4.1、outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OK — §4.2、outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4
- §4.3 OK — §4.3、outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量
- §4.4 OK — §4.4、outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch1. 核心抽象
- §4.5 OK — §4.5、outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F2
- §4.6 OK — §4.6、outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F3

## Probes
- 缺数字: §3.0 缩写表未收 `DM`（Direct Map），而 `DM` 从 §3.1「建 DM」起全篇使用，读者查询无门。
- 回读: §3.3「收口填充量」要先跳到 §3.5 才知道指 `.bss` 末尾的 2 MiB 对齐语句，术语表也没有「跨距收口」条目。
- 未读懂处: §4.3「两者都带 `PteChannel` 参数」——`PteChannel` 全篇只出现这一次，没有定义、没有锚点。
- 格式: §3.2「（boot monitor） 走」与 §4.5.1「在 调用序合并后」各有一个多余空格，像替换残留。
- 结构判定: Ch3 的 §3.0 缩写表与章末术语表分工不清（前者混收缩写与概念），查一个词要先猜它在哪张表。

SUBAGENT WORK END
