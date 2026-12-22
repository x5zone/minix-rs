<!-- wf5 {"body_sha": "018505f3c3e76dbd4d4584cec682c28fc48645ffa21aa63a040ef7752e7a00fd", "commit": "a353458d26272f130431a260e9b4713607cc32f7", "dispatch": "ses_wf502highebodych306instrua74e7cc89560", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r06-821c4f46/artifact/body-ch34-5c2c57ec.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r06-821c4f46/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r06", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §4.1 — 「守卫的原因见 §3.1/§3.5」指路落空：`AlreadyMapped` 守卫的理由在 §3.4（`map_huge` 的守卫段）与 §3.6（自举根的安全阀），§3.1 讲链接脚本形态、§3.5 讲跨距收口，两处都没有这个守卫的因果。 — 最小修法：把括注改为「见 §3.4/§3.6」。 — 依据: §3.4, §3.6

## Verdicts
- §3 OK — 依据: outline-ch34:§Ch3 大纲（Rust 设计决策）、code:§Ch3. 决策清单
- §3.0 OK — 依据: outline-ch34:§本质 / 大纲原则、code:§Ch1. 核心抽象
- §3.1 OK — 依据: outline-ch34:§3.1、fact:fact#F1
- §3.2 OK — 依据: outline-ch34:§3.2、fact:fact#F4
- §3.3 OK — 依据: outline-ch34:§3.3、fact:fact#F1
- §3.4 OK — 依据: outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 依据: outline-ch34:§3.5、fact:fact#F1
- §3.6 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.7 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.8 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch4. 衔接声明
- §失败现场： OK — 依据: outline-ch34:§3.1、fact:fact#F1
- §4.0 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明
- §4.1 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F1
- §4.2 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4
- §4.3 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量
- §4.4 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch4. 衔接声明
- §4.5 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:pre
- §4.6 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:pre、fact:fact#F2
- §4 RESOLVED — F-f6f687e5aeb2 — "本章只给当前实现与判据。"

## Probes
- 未落地前置: 无；§4.0 的阅读基础已列 §3.4–§3.6（大页能力、跨距收口、建根次序），§4.4 用到的 §3.3 栈顶公式在 §3.3 已给。
- 概念图: 链接形态（AT/LMA）→ kern_size → kern_stack_top；HugePages/BootPageSupport → Step 1/2 粒度；HigherHalf → delta/direct leg。
- 结构判定: Ch3 按脚本形态→解析器→栈顶→大页→跨距→建根→跳转→接收推进，Ch4 按脚本→ELF→建根→跳转→全路径→C 对照推进，依赖单调，无需调整节序。
- 回读: §4.2 的「同一份解析结果、五种去向」与表列五行一致。

SUBAGENT WORK END
