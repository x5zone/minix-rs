<!-- wf5 {"body_sha": "2e098d1d58e6076c2652add2ab3cedd35c4dd54a21311a7c59fe24c5ecafe517", "commit": "9f6de40c0e22b4cb57b4bedc7326f0de4c0cd192", "dispatch": "ses_wf502highebodych320editor28b331a892bb", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r20-d6d35596/artifact/body-ch34-d062103a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r20-d6d35596/editor.prompt.md": 1.0}, "role": "editor", "round": "r20", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch34", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "d51b44baf4ec4d7d20b22545bdbe77a6f05cf17ca57b76d077483786ea03000b"}} -->
## Findings
- [P2] §3.1 — 大纲 §3.1 明确要求讲清 M-2「三形态不合并为一份模板」（合并模板 + `build.rs --defsym` 会新增生成层并须同步 `check-layout` 预期表与链接脚本测试），正文 §3.1 与 §4.1 只描述三份脚本的差异，没有这条决策与否决理由，读者看不到为何保留三份明文脚本。 — 在 §3.1 取舍表补一行「合并模板 + `build.rs --defsym`：否，新增生成层且须同步 `check-layout` 预期表与链接脚本测试」，或补一句等价说明。 — 依据: outline-ch34:§3.1、code:§Ch3. 决策清单
- [P3] §4.5 — §4.5.1 把 `resume_additive` 的加性阶段次序写成「validate/落 KernelInfo/记录根/establish DM」，与源码（先 `set_current_root_phys` 记录根、再 `store_kernel_info` 落 KernelInfo、最后 `establish_boot_dm`）以及 §3.8/§4.5 的「记录活动根、落 `.bss`、建 DM」相反。 — 把括号内次序改为「validate/记录根/落 KernelInfo/establish DM」。 — 依据: code:§Ch4. 衔接声明

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（Rust 设计决策）、code:§Ch2. 四条不变量、fact:fact#F3
- §3.0 OK — 对照 outline-ch34:§构件声明、code:§Ch3. 决策清单
- §3.1 OPEN — 依据: outline-ch34:§3.1、code:§Ch3. 决策清单
- §3.2 OK — 对照 outline-ch34:§3.2、code:§Ch3. 决策清单、fact:fact#F4
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch2. 四条不变量、fact:fact#F1
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch2. 四条不变量、fact:fact#F1
- §3.6 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量、fact:fact#F3
- §3.7 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch3. 决策清单、fact:fact#F3
- §3.8 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch3. 决策清单、fact:fact#F3
- §失败现场： OK — 对照 outline-ch34:§构件声明、outline-ch34:§3.1、outline-ch34:§3.2
- §小结 OK — 对照 outline-ch34:§构件声明、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §术语 OK — 对照 outline-ch34:§构件声明、outline-ch34:§3.3
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明
- §4.0 OK — 对照 outline-ch34:§构件声明、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F1
- §4.2 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4、code:§Ch3. 决策清单
- §4.3 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量、fact:fact#F3
- §4.4 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch3. 决策清单
- §4.5 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、code:§Ch4. 衔接声明
- §4.6 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F3、code:§Ch2. 四条不变量
- §小结 OK — 对照 outline-ch34:§构件声明、outline-ch34:§4.5/4.6 完整路径与 C 对照
- §术语 OK — 对照 outline-ch34:§构件声明、code:§Ch4. 衔接声明

## Probes
- 可删句: §4.5.1 末段「x86 的完整 stub 就是上面这一段；」紧接 stub 指令复述同一件事，删去不损失信息。
- 结构判定: Ch3 逐节给设计取舍与失败对照、Ch4 按实现顺序给 Rust 节选并以 C 对照收束，章型结构成立；§3.1 的 M-2 取舍缺失见 Findings。
- 读者路径: §3.0 的缩写表与 §4.0 的阅读基础能把读者带到 §3.4–§3.6 的大页、收口与建根，路线可走通。
- 自评: 对照 outline-ch34:§3.1–§3.8、§4.1–§4.6 与 code:§Ch2–Ch4 逐节核查，阻断项仅 §3.1 一处。

SUBAGENT WORK END
