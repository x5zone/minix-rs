<!-- wf5 {"body_sha": "c3b361c666dee10bd2a46748e2cfc4136d21124519f37c6b59857595c5e94a7a", "commit": "e8bf5eac14ea079a2bcff14fd3e4456c073e5d9c", "dispatch": "ses_wf502highebodych316beginnd8c7f99cf777", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r16-cbe3d9d3/artifact/body-ch34-08a0e85d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r16-cbe3d9d3/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r16", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §4.3 — 代码摘录里的局部名没有对上正文：「`e2`」全篇只出现一次且未定义（前文只解释了「`e3`」「`pd`」「`i2`」），「`device_windows`」又与另一张表的「`device_window_regions()`」容易混为一谈。 — 「`e2`」改成「PD 条目」或在首次出现处括注；「`device_windows`」处补一句它来自「`identity_device_windows()`」。 — 依据: §3.4
- [P3] §3.6 — 「分配器换手用单一 `resume(base, next, end)`」只给签名，没有说三个形参各是什么，初学者读不出换手时传什么。 — 每个形参加半句说明（起点、续游标、上界）。 — 依据: §3.6
- [P3] §4.4 — 「六条对四行……多出来的三条」算术对不上：六减四是二；三条是对「有指令对应的三条 C 行」说的，第四条 `push %eax` 由寄存器绑定承担。 — 改成「与三条有指令对应的 C 行相比多出三条（第四条 `push %eax` 由寄存器绑定承担）」。 — 依据: §4.4
- [P3] §4.2 — 「直接调用这个 `pub unsafe fn` 的读者仍必须先校验布局」里的「这个」有两个候选（上文同时讲了物理地址版与缓冲区版），读者不确定指谁。 — 点名 `load_segments_into_buffer`。 — 依据: §4.2
- [P3] §术语（Ch4） — `kmain` 被定义成「内核的 C 入口对应物」，读者会以为它是 C 函数，而 §3.7 说「生产 `kmain` 是普通 Rust 函数」。 — 改成「内核入口（对应 C 的 `kmain`）」。 — 依据: §4.6

## Verdicts
- §3 OK — 依据: outline-ch34:§Ch3 大纲（Rust 设计决策）、code:§Ch3. 决策清单
- §3.0 OK — 依据: outline-ch34:§Ch3 大纲（Rust 设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 依据: outline-ch34:§3.1、fact:fact#F1
- §3.2 OK — 依据: outline-ch34:§3.2、fact:fact#F4
- §3.3 OK — 依据: outline-ch34:§3.3、code:§Ch2. 四条不变量
- §3.4 OK — 依据: outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 依据: outline-ch34:§3.5、code:§Ch2. 四条不变量
- §3.6 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.7 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch3. 决策清单
- §3.8 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §失败现场： OK — 依据: outline-ch34:§构件声明、code:§Ch4. 衔接声明
- §小结 OK — 依据: outline-ch34:§构件声明
- §术语 OK — 依据: outline-ch34:§构件声明
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明
- §4.0 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F1
- §4.2 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4
- §4.3 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量
- §4.4 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch3. 决策清单
- §4.5 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F2
- §4.6 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F3
- §小结 OK — 依据: outline-ch34:§构件声明
- §术语 OK — 依据: outline-ch34:§构件声明

## Probes
- 未读懂处: §3.6「分配器换手用单一 `resume(base, next, end)`」三个形参各指什么没有交代。
- 回读: §4.3「第二次安装看到 `e2` 已 present」需要回看前文才能确定它指 PD 条目。
- 外部知识缺口: §4.1 的 Sv39 `VPN[2]` 复算要求知道 39 位符号扩展；正文给了公式与复算命令，可以自查。
- 结构判定: Ch3 八节加失败现场/小结/术语、Ch4 七节加小结/术语，次序与 outline-ch34 一致。
- 详略判定: 按 outline-ch34 主线，§3.5 的跨距收口与 §3.6–§3.8 的次序约束展开充分；§3.4 的大页能力能完成「说明 split_huge 为何归 HugePages」的学会目标。

SUBAGENT WORK END
