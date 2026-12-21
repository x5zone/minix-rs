<!-- wf5 {"body_sha": "4986fd4db61e09b7b649631705076fa8a020d8d14d33e277db64e3e49a79871e", "commit": "bf01b7c2af2e23f656d3890997a51ee5dce1ffc5", "dispatch": "ses_wf502highebodych305instru5039047d9b8a", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r05-50e4a2aa/artifact/body-ch34-31ad9560.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r05-50e4a2aa/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r05", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §3.3 — 「同族的 `syscall_entry` 也由 `minix_arch::syscall_entry_va()` 唯一提供，不设交接字段」在本篇只出现这一次，既无定义也无后文，读者不知道它指什么。 — 删去，或补一句它是什么、哪个阶段讲。 — 依据: §3.3, outline-ch34:§3.3
- [P3] §3.4 — 理由（1）用 `A::DirectMap`/`A::DmInstaller`，同段又两次用 `BootPageSupport`；三个名字在本篇都只出现在这一段，无定义或指针，读者无法核对「一个 bound 同时取到窗口常量与装叶实现」。 — 各补一句所指（或指向 01 篇的定义节），或把理由改成不依赖这些名字的表述。 — 依据: §3.4, outline-ch34:§3.4
- [P3] §4.0 — 问题入口承诺「并标出每一步失败时现场在哪里」，与 §4 章首「失败形态回指第 3 章」「失败对照只在设计章」相反，读者按承诺找失败现场会落空。 — 把承诺改成回指第 3 章，或恢复每步一句现场。 — 依据: §4.0, outline-ch34:§Ch4 大纲（实现详解）
- [P3] §4.3 — 「两处实现约束（失败形态见 §3.6）……下面只说明当前守卫怎样避开它们」两头落空：下面没有说明（下一段是入口栈对齐与 SSE），而 §3.6 又把同一例子推回 §4.3（「另一个例子……见 §4.3」）。 — 在 §3.6 写全推演、§4.3 只留一句结论，或修正双向回指并删掉「下面……」。 — 依据: §4.3, outline-ch34:§4.3/4.4 建根与成对跳转
- [P3] §4.5 — 三处回指不落地：`§4.2 的第一处反向推演`（§4.2 无此标号）、`这条分界与代价见 §3.8`（§3.8 只讲接收侧两条路径）、`构建形态的取舍见 §3.7`（§3.7 讲 `HigherHalf` 契约）。 — 分别改为实际落点（§4.2 的 BSS 清零段、§3.1/§4.5、§4.5.1）或删去指针。 — 依据: §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照

## Verdicts
- §3 OK — §3, outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.0 OK — §3.0, outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.1 OK — §3.1, outline-ch34:§3.1, fact:fact#F1
- §3.2 OK — §3.2, outline-ch34:§3.2, fact:fact#F4
- §3.3 OK — §3.3, outline-ch34:§3.3, fact:fact#F3
- §3.4 OK — §3.4, outline-ch34:§3.4, code:§Ch2. 四条不变量
- §3.5 OK — §3.5, outline-ch34:§3.5, fact:fact#F1
- §3.6 OK — §3.6, outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 OK — §3.7, outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch4. 衔接声明
- §3.8 OK — §3.8, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — §失败现场：, outline-ch34:§3.1
- §4 OPEN — F-f6f687e5aeb2
- §4.0 OK — §4.0, outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — §4.1, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1
- §4.2 OK — §4.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — §4.3, outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.4 OK — §4.4, outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch4. 衔接声明
- §4.5 OK — §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — §4.6, outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F3

## Probes
- 未落地前置: §3.5 `plan_dm_policy` 只出现一次，无定义或指针，读者不知道 DM 策略与页尺寸阶梯的关系。
- 概念链: §3.1 三形态/`p_paddr` → §3.2 解析器 → §3.3 栈顶 → §3.4 大页 → §3.5 收口 → §3.6 建根 → §3.7 跳转 → §3.8 接收；依赖顺序成立。
- 节序建议: 保持现序；§3.4 必须在 §3.5 之前（收口选粒度依赖大页阶梯），§3.6→§3.7→§3.8 亦成立。

SUBAGENT WORK END
