<!-- wf5 {"body_sha": "395225c24f9becf54d4377638ee80c5a7c576e64f3280268b2f278df1d55e089", "commit": "a1a343605f9dbb2b4eb4c3a244cc7c3c05e195a0", "dispatch": "ses_wf502highebodych315instru57b5cc3633a9", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r15-9080d1f5/artifact/body-ch34-fe45edea.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r15-9080d1f5/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r15", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §4.3 — 「供 AP 实模式跳板使用（`AP_STARTUP_PA = 0x5000`）」里的 AP 与实模式跳板在本篇没有定义或指针，初学者不知道这条低 2 MiB 窗口为什么必须存在。 — 补一句「AP（应用处理器）从实模式经 0x5000 跳板进入内核，跳板页必须在 Step 1 恒等映射」。 — 依据: outline-ch34:§4.3/4.4 建根与成对跳转
- [P3] §4.5 — §4.0 说本章沿「两条真实入口」展开，本节却列「四条路径」（§4.5.1 又列五行），三者之间没有映射说明，读者建不起全章路线。 — 在 §4.5 开头加一句「四条路径分属两条入口：A 属跨镜像接收链，B/C 属直核自引导链，inline 测试载体不是生产入口」。 — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照

## Verdicts
- §3 OK — outline-ch34:§本质 / 大纲原则, code:§Ch3. 决策清单
- §3.0 OK — outline-ch34:§Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:fact#F1
- §3.2 OK — outline-ch34:§3.2, fact:fact#F4
- §3.3 OK — outline-ch34:§3.3, code:§Ch3. 决策清单
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch2. 四条不变量
- §3.6 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch4. 衔接声明
- §3.8 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch4. 衔接声明
- §失败现场： OK — outline-ch34:§构件声明, code:§Ch3. 决策清单
- §小结 OK — outline-ch34:§构件声明
- §术语 OK — outline-ch34:§构件声明
- §4 OK — outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.0 OK — outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1
- §4.2 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.4 OK — outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch4. 衔接声明
- §4.5 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F2
- §小结 OK — outline-ch34:§构件声明
- §术语 OK — outline-ch34:§构件声明

## Probes
- 未落地前置: §3.4/§3.6 使用的 Step 编号（Step 1 恒等、Step 2 高半、Step 2b/2c 设备窗口、Step 3 enable）在 §3.0 的阅读基础里没有登记，编号体系到 §4.3 才交代来自 01 篇 4.1 节。
- 结构判定: Ch3/Ch4 的节序与大纲逐节一致（3.1→3.8、4.1→4.6），概念依赖顺序成立，无需调整节序。

SUBAGENT WORK END
