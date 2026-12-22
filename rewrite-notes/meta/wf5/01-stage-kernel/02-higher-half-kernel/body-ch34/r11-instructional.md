<!-- wf5 {"body_sha": "70b51b95f0e79d6b971bfe2117a65a1ba6aaabf8d5ffabaae5b14d63928c8dcf", "commit": "bd959db93e68a35cbf0155889b1fab18911f4c2d", "dispatch": "ses_wf502highebodych311instru2a229dbc2baf", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r11-1a97ccc1/artifact/body-ch34-c731d59a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r11-1a97ccc1/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r11", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §4.3 — 「`BootWindows` 的容量是 180 个窗口，编译期 `BOOT_WINDOW_FLOOR` 保证至少容纳…」的清单漏了直核调用者栈窗口：`os/kernel/src/lib.rs` 的下界算式含它，同节上文也说这个窗口不能省，读者按清单估容量会少算一个。 — 最小修法：清单里补「直核调用者栈」。 — 依据: outline-ch34:§4.3/4.4 建根与成对跳转
- [P3] §3.5 — 「`arch_boot_impl` 调用 `plan_boot_pages`（…），后者以 `BootPagePolicyError` 返回失败」的「后者」最近的名字是 `plan_dm_policy`，实际指 `plan_boot_pages`，读者会错指。 — 最小修法：把「后者」写成「`plan_boot_pages`」。 — 依据: outline-ch34:§3.5

## Verdicts
- §3 OK — outline-ch34:§本质 / 大纲原则, code:§Ch1. 核心抽象
- §3.0 OK — outline-ch34:§本质 / 大纲原则, outline-ch34:§构件声明
- §3.1 OK — outline-ch34:§3.1, fact:fact#F1
- §3.2 OK — outline-ch34:§3.2, fact:fact#F4
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch2. 四条不变量
- §3.6 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单
- §3.8 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch4. 衔接声明
- §失败现场： OK — outline-ch34:§3.1, fact:fact#F1
- §小结 OK — outline-ch34:§Ch3 大纲（Rust 设计决策）
- §术语 OK — outline-ch34:§本质 / 大纲原则
- §4 OK — outline-ch34:§Ch4 大纲（实现详解）, code:§Ch1. 核心抽象
- §4.0 OK — outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.4 OK — outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch3. 决策清单
- §4.5 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照, code:§Ch4. 衔接声明
- §4.6 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F3
- §小结 OK — outline-ch34:§Ch4 大纲（实现详解）
- §术语 OK — outline-ch34:§Ch4 大纲（实现详解）

## Probes
- 未落地前置: §3.6 / 01 篇 §4.1 — Step 1–4 的编号体系在 §3.6 整表使用，来源到 §4.3 才点名「沿用 01 篇 4.1 节所立的 Step 编号」，§4.0 的阅读基础也没有列它。
- 结构判定: §3 按「链接形态→解析→栈顶→大页→收口→建根→跳转→接收」递进，§4 按「脚本→解析装载→建根→跳转→全路径→C 对照」对应，未发现需要调序的依赖倒置。
- 可删句: §4.3「（编码即上句 `flags_to_pte` 的 `PWT|PCD`）」与紧邻上句重复。

SUBAGENT WORK END
