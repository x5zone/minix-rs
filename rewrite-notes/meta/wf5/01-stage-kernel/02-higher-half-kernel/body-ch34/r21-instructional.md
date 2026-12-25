<!-- wf5 {"body_sha": "77e1fb5b221d1649c9643960ecc651d74b29db0d9ebfa978e3182c38d5460a94", "commit": "cbf93f4bdae32e44c3b56a0e5d7e074fda0f8fbf", "dispatch": "ses_wf502highebodych321instru1fb435c39890", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r21-069e4b01/artifact/body-ch34-b0bcf02c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r21-069e4b01/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r21", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch34", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "d51b44baf4ec4d7d20b22545bdbe77a6f05cf17ca57b76d077483786ea03000b"}} -->
## Findings
- [P3] §3.1 — 「四个量里前三个」没有先点名四个量，上一张表又按 x86_64 与 aarch64/riscv64 拆成五行，读者无法确认第四量是 `entry_point` — 最小修法：改为「`KernelLoadResult` 的四个量（`kern_virt_base`、`kern_phys_base`、`kern_size`、`entry_point`）里前三个由外部装载器从 `PT_LOAD` 段现算…」 — 依据: §3.1、§3.0、outline-ch34:§3.1
- [P3] §3.2 — `segment_spans` 首次在错误分类段被拿来做行为断言，却是无定义、无锚点、无指路的裸名字，读者在 §4.2 的装载代码之前不知道它是函数还是字段 — 最小修法：首次出现写成 [`fn segment_spans`](os/boot-shim/src/loader.rs:fn segment_spans) 并补一句「把段换算成源/目标区间」，或括注「见 §4.2」 — 依据: §3.2、§4.2
- [P3] §3.7 — 「表里三条是调用者要保证的」紧接在四行的取舍表之后，但取舍表不含调用者保证，读者须跳回前面的前置条件表才知道指第 1、2、5 行 — 最小修法：改成「前置条件表第 1、2、5 行的三条是调用者要保证的；还有一条是链接布局的前提：…」 — 依据: §3.7、§3.0
- [P3] §4.3 — 节末「入口栈对齐与 SSE」讲的是 `_start` 与 `jump_to_kmain` 的栈对齐及 x86_64/aarch64 目标特性，却挂在「自举根的建立与开启」之下，按节题找跳转对齐实现的读者不会翻到这里 — 最小修法：把这一整段移到 §4.4（三架构 asm 之前作前提，或三条实现约束之后），§4.3 收在 `enable` 与五步对照 — 依据: §4.3、§4.4、§3.7、outline-ch34:§4.3/4.4 建根与成对跳转
- [P3] §4.4 — 表后段前两句把上一条 `auipc/bltu` 已讲清的两条通路后果（direct leg 加 `delta` 才落高半、resume leg 不再加）逐句重说，整段只有 `checked_sub`/`expect` 的前提检查是新信息 — 最小修法：删去从「若直接 `jalr`」到「不能再加 `delta`」两句，保留 `checked_sub` 与 `expect` 的说明 — 依据: §4.4、§3.7

## Verdicts
- §3 OK — 对照 §3、§3.0、outline-ch34:§本质 / 大纲原则
- §3.0 OK — 对照 §3.0、§3、outline-ch34:§构件声明
- §3.1 OK — 对照 §3.1、§3.0、outline-ch34:§3.1
- §3.2 OK — 对照 §3.2、§3.0、outline-ch34:§3.2
- §3.3 OK — 对照 §3.3、§3.0、outline-ch34:§3.3
- §3.4 OK — 对照 §3.4、§3.0、outline-ch34:§3.4
- §3.5 OK — 对照 §3.5、§3.0、outline-ch34:§3.5
- §3.6 OK — 对照 §3.6、§3.0、outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.7 OK — 对照 §3.7、§3.0、outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.8 OK — 对照 §3.8、§3.0、outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — 对照 §失败现场：、§3.1、§3.2、outline-ch34:§构件声明
- §小结 OK — 对照 §小结、§3.1–§3.8、outline-ch34:§构件声明
- §术语 OK — 对照 §术语、§3.0、outline-ch34:§构件声明
- §4 OK — 对照 §4、§4.0、outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — 对照 §4.0、§4、outline-ch34:§构件声明
- §4.1 OK — 对照 §4.1、§3.1、outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OK — 对照 §4.2、§3.2、outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4
- §4.3 OK — 对照 §4.3、§3.6、outline-ch34:§4.3/4.4 建根与成对跳转
- §4.4 OK — 对照 §4.4、§3.7、outline-ch34:§4.3/4.4 建根与成对跳转
- §4.5 OK — 对照 §4.5、§3.8、outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — 对照 §4.6、§3.1、outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F1
- §小结 OK — 对照 §小结、§4.5、§4.6、outline-ch34:§构件声明
- §术语 OK — 对照 §术语、§4.0、outline-ch34:§构件声明

## Probes
- 未落地前置: §4.5 句中 `DtbMemoryMap::new(&fdt, fw_end)` 与 `normalize_param_buf` 两个 helper 无本章落点或锚点，`fw_end` 也未说明来源（按字面可解）
- 结构判定: §3 按链接形态→解析器→栈顶→大页→跨距→建根→跳转→接收路径递进，§4 按脚本→解析→建根→跳转→完整路径→C 对照展开；仅 §4.3 末段归属已记 [P3]
- 章末掌握物: §3 小结五条逐节回收 §3.1–§3.8（含 §3.4 大页与映射/跳转契约），§4 小结三条回收装载、建根与三架构跳转差异
- 回读: §3.4 的 `AlreadyMapped` 两类分支与 §3.6 的 Step 2 守卫互指，读到 §3.6 需回看 §3.4
- 可删句: §4.4 表后段前两句与 `auipc/bltu` 条目同义重复（已另记 §4.4 [P3]）
- 三架构点题: §3.1「同一条不变量」、§3.8「差异不改变 J4 的契约」、§4.4「三份实现做同一件事，指令不同」均点明实现各异、语义同一
- 未读懂处: §4.5 的 `reserved`/`param_buf` 未点明所属结构（按 `BootReport` 字段理解）

SUBAGENT WORK END
