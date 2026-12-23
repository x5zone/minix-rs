<!-- wf5 {"body_sha": "bec19df7f6a04e20fe54abbc28cd477cde9ae1b3d59ac8f37515e90e6641e2ce", "commit": "b7a851ceedad0e26e5ed62e3e4f786fac7202fca", "dispatch": "ses_wf502highebodych318instru4d096fa4939b", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r18-e7a5e0e3/artifact/body-ch34-bf45d29b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r18-e7a5e0e3/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r18", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §4.3 — 「直核侧不加」省了宾语：本节上文已给直核通路加了调用者栈窗口与 x86 低 2 MiB 窗口，读者会读成「直核侧一个窗口都不加」。 — 改为「直核侧不加 shim/arena 这两类」。 — 依据: outline-ch34:§4.3/4.4 建根与成对跳转

## Verdicts
- §3 OK — 对照 outline-ch34:§构件声明、code:§Ch3. 决策清单
- §3.0 OK — 对照 outline-ch34:§Ch3 大纲（Rust 设计决策）、code:§Ch1. 核心抽象
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F1、code:§Ch2. 四条不变量
- §3.2 OK — 对照 outline-ch34:§3.2、fact:fact#F4、code:§Ch3. 决策清单
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch3. 决策清单、code:§Ch2. 四条不变量
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch2. 四条不变量、fact:fact#F1
- §3.6 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.7 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch3. 决策清单
- §3.8 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §失败现场： OK — 对照 outline-ch34:§3.1、outline-ch34:§3.2
- §小结 OK — 对照 outline-ch34:§构件声明、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §术语 OK — 对照 outline-ch34:§构件声明、outline-ch34:§本质 / 大纲原则
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明
- §4.0 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F1
- §4.2 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4
- §4.3 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量、fact:fact#F3
- §4.4 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch3. 决策清单
- §4.5 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、code:§Ch4. 衔接声明
- §4.6 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F2、fact:fact#F3
- §小结 OK — 对照 outline-ch34:§构件声明、outline-ch34:§4.5/4.6 完整路径与 C 对照
- §术语 OK — 对照 outline-ch34:§构件声明、outline-ch34:§Ch4 大纲（实现详解）

## Probes
- 未落地前置: §3.6 与 §4.3 的四处 `[ARCH: …]` 标记在本章切片里没有一次说明它表示什么档位，读者只能从括注内容推断它是对 C 设计的偏离登记。
- 结构判定: 两章节序都按依赖单调排列（Ch3 形态→解析→栈顶→大页→收口→建根→跳转→接收；Ch4 脚本→解析→建根→跳转→全路径→C 对照），前节结论是后节前提，不需要调整节序。

SUBAGENT WORK END
