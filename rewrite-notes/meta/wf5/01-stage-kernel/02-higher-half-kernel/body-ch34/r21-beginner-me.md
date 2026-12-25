<!-- wf5 {"body_sha": "219dc1b2d559a6aa49bdea9a4cf2549d1c1553b78f53aa9aa399ca8e7ffcb69a", "commit": "cbf93f4bdae32e44c3b56a0e5d7e074fda0f8fbf", "dispatch": "ses_wf502highebodych321beginnde1a5e2bb685", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r21-069e4b01/artifact/body-ch34-b0bcf02c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r21-069e4b01/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r21", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch34", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "d51b44baf4ec4d7d20b22545bdbe77a6f05cf17ca57b76d077483786ea03000b"}} -->
## Findings
- [P3] §3.6 — 「先映射高半再开分页，开分页的瞬间 PC 还在低半，取指 fault」与上表 Step 2（高半映射）→ Step 3（enable）的正常次序相同，真正缺少的是 Step 1 恒等窗口，初学者会误以为表中顺序本身会 fault — 最小修法：改为「只映射高半、不铺 Step 1 恒等窗口就开分页，开分页的瞬间 PC 还在低半，取指 fault」 — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约

## Verdicts
- §3 OK — 对照 outline-ch34:§本质 / 大纲原则、outline-ch34:§构件声明、code:§Ch2. 四条不变量
- §3.0 OK — 对照 outline-ch34:§本质 / 大纲原则、outline-ch34:§Ch3 大纲（Rust 设计决策）、code:§Ch1. 核心抽象
- §3.1 RESOLVED — F-d76d1942ce36 — "合并三份脚本为一份模板 + `build.rs --defsym`"
- §3.2 OK — 对照 outline-ch34:§3.2、code:§Ch3. 决策清单、fact:fact#F4
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch3. 决策清单、fact:fact#F2
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch2. 四条不变量、fact:fact#F1
- §3.6 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量、code:§Ch3. 决策清单
- §3.7 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch3. 决策清单
- §3.8 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §失败现场： OK — 对照 outline-ch34:§构件声明、outline-ch34:§3.1、fact:fact#F1
- §小结 RESOLVED — F-487e894a0f3a — "映射与跳转契约：riscv64 仅在 direct leg 加条件 `delta`；分配器换手用单一 `resume` 续游标、不重发页"
- §术语 OK — 对照 outline-ch34:§构件声明、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §4 OK — 对照 outline-ch34:§构件声明、outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.1 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、code:§Ch3. 决策清单、fact:fact#F1
- §4.2 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、code:§Ch3. 决策清单、fact:fact#F4
- §4.3 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量、code:§Ch3. 决策清单
- §4.4 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch3. 决策清单
- §4.5 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、code:§Ch4. 衔接声明、fact:fact#F3
- §4.6 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F3、code:§Ch2. 四条不变量
- §术语 OK — 对照 outline-ch34:§构件声明、outline-ch34:§Ch4 大纲（实现详解）

## Probes
- 未读懂处: §3.6 第 413 段的 `[ARCH: ...]` 标记首次出现时没有说明含义，初学者不知道它是架构演进标记还是正文内容。
- 回读: §3.1 的六行登记表与 §3.6 的步骤表需要来回对照，才能拼出三种链接形态各自的执行视图。
- 结构判定: §3 从链接形态、解析器、栈顶、大页、跨距到建根与跳转逐节推进；§4 按 §4.1→§4.6 的实现顺序可跟读，§4.5 状态表收束清楚。

SUBAGENT WORK END
