<!-- wf5 {"body_sha": "19ae89edaa9541b1fb5b1d081dc90ffd70c16c5c0880236b4324f82690ecd1a3", "commit": "7dabf5c42f83b54dd3a49bfd0f5a017d9963a2f7", "dispatch": "ses_wf502highebodych324refere82ad9bf5a982", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r24-e5c49c98/artifact/body-ch34-bb1cec55.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r24-e5c49c98/reference.prompt.md": 1.0}, "role": "reference", "round": "r24", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch34", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "983db3a2d921b9e33f99b2179bec6b7a011f5fa935718d9e0e2b4c5f7cac3f01"}} -->
## Findings
- [P3] §3.6 — 「另一个例子（恒等映射只覆盖可用内存、不映射 loader 代码与栈，切换后的第一条指令或第一次压栈同样 fault）见 §4.3」按指针跳到 §4.3 只能读到约束「恒等窗口覆盖 loader 代码与栈所在页」，看不到该反例与 fault 后果 — 最小修法：括注改为「对应的实现约束见 §4.3 末『两处实现约束』」，或把这个反例补进 §4.3 — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约

## Verdicts
- §3 OK — 依据: outline-ch34:§Ch3 大纲（Rust 设计决策）、code:§Ch3. 决策清单
- §3.0 OK — 依据: outline-ch34:§构件声明、outline-ch34:§本质 / 大纲原则
- §3.1 OK — 依据: outline-ch34:§3.1、code:§Ch3. 决策清单、fact:fact#F1
- §3.2 OK — 依据: outline-ch34:§3.2、code:§Ch3. 决策清单、fact:fact#F4
- §3.3 OK — 依据: outline-ch34:§3.3、code:§Ch3. 决策清单、fact:fact#F2
- §3.4 OK — 依据: outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 依据: outline-ch34:§3.5、code:§Ch3. 决策清单、fact:fact#F1
- §3.6 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.7 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch3. 决策清单
- §3.8 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch4. 衔接声明
- §失败现场： OK — 依据: outline-ch34:§构件声明、outline-ch34:§3.1、outline-ch34:§3.2
- §小结 OK — 依据: outline-ch34:§构件声明、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §术语 OK — 依据: outline-ch34:§构件声明、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明
- §4.0 OK — 依据: outline-ch34:§构件声明、outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、code:§Ch4. 衔接声明、fact:fact#F1
- §4.2 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4
- §4.3 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量
- §4.4 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量、fact:fact#F3
- §4.5 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照、code:§Ch4. 衔接声明、fact:fact#F3
- §4.6 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F3、fact:fact#F4
- §小结 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）、outline-ch34:§4.5/4.6 完整路径与 C 对照
- §术语 OK — 依据: outline-ch34:§构件声明、outline-ch34:§Ch4 大纲（实现详解）

## Probes
- 缺数字: §4.3 的 `BOOT_IDENTITY_MAP_END` 只给符号锚点，具体数值需回看 `os/arch/src/lib.rs`；不影响查阅路径
- 回读: §4.5.1 的 `resume_after_v1_decode`、六个落地区与 `BootAlloc::resume` 需回看 §3.7、§3.8 与 01 篇 §4.6 才完整
- 结构判定: 23 个位置均可独立查读；除 §3.6 的那一处反例指路外，交叉指针都能落到目标节
- 速查项: §3.0 缩写表 10 项覆盖 `wire`/`delta`/`DM`/`BootHandoffV1` 等高频名，`Step 1–4` 与 `J1–J4` 均有落点说明

SUBAGENT WORK END
