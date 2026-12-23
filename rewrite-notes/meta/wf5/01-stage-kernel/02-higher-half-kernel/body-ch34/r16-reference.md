<!-- wf5 {"body_sha": "653e5cd25acab7fef9f48821b4e996fc698cc436866c21487190039aa3e9a392", "commit": "e8bf5eac14ea079a2bcff14fd3e4456c073e5d9c", "dispatch": "ses_wf502highebodych316referef02097930dbb", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r16-cbe3d9d3/artifact/body-ch34-08a0e85d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r16-cbe3d9d3/reference.prompt.md": 1.0}, "role": "reference", "round": "r16", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings

- [P3] §3.5 — 「三份脚本在收口之后各记一个 `__image_end`」与两条 `ASSERT` 的说明没有任何锚点，而大纲把 `aarch64.ld:__image_end`、`riscv64.ld:__image_end` 列为本节代码锚点，参考读者只能自己去 grep。 — 最小修法：给 `__image_end` 补 `[__image_end](os/kernel-image/riscv64.ld)`（aarch64 同），或链接 ASSERT 所在的脚本。 — 依据: §3.5, §4.1
- [P3] §4.5 — 状态表「栈指针」行的「入口 RSP = stack_top − 24」没有指回唯一推导它的 §3.7，参考读者按表查不到 −24 的来历。 — 最小修法：在该行的依据列补「推导见 §3.7」。 — 依据: §4.5, §3.7

## Verdicts

- §3 OK — §3, outline-ch34:§Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单, fact:pre
- §3.0 OK — §3.0, outline-ch34:§Ch3 大纲（Rust 设计决策）, code:§Ch1. 核心抽象
- §3.1 OK — §3.1, outline-ch34:§3.1, code:§Ch3. 决策清单, fact:fact#F1
- §3.2 OK — §3.2, outline-ch34:§3.2, code:§Ch3. 决策清单, fact:fact#F4
- §3.3 OK — §3.3, outline-ch34:§3.3, code:§Ch2. 四条不变量, fact:fact#F1
- §3.4 OK — §3.4, outline-ch34:§3.4, code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.5 OK — §3.5, outline-ch34:§3.5, code:§Ch2. 四条不变量, fact:fact#F1
- §3.6 OK — §3.6, outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.7 OK — §3.7, outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.8 OK — §3.8, outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §失败现场： OK — §失败现场：, outline-ch34:§构件声明, §3.1, §3.2
- §小结 OK — §小结, outline-ch34:§构件声明, code:§Ch3. 决策清单
- §术语 OK — §术语, outline-ch34:§构件声明, code:§Ch3. 决策清单
- §4 OK — §4, outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明, fact:pre
- §4.0 OK — §4.0, outline-ch34:§Ch4 大纲（实现详解）, code:§Ch1. 核心抽象
- §4.1 OK — §4.1, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1
- §4.2 OK — §4.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4, code:§Ch4. 衔接声明
- §4.3 OK — §4.3, outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §4.4 OK — §4.4, outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §4.5 OK — §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照, code:§Ch4. 衔接声明
- §4.6 OK — §4.6, outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F2, fact:fact#F3
- §小结 OK — §小结, outline-ch34:§构件声明, code:§Ch4. 衔接声明
- §术语 OK — §术语, outline-ch34:§构件声明, code:§Ch4. 衔接声明

## Probes

- 缺数字: §4.4 的 delta 只有公式 `kern_virt_base − kern_phys_base`，没有当前 riscv64 工件的差值数值；参考查表时要自己找两个基址相减。
- 结构判定: §3 与 §4 各有一个同名「小结」与「术语」三级标题，目录里重名，查表时先要按前后节判断属于哪一章。

SUBAGENT WORK END
