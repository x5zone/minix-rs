<!-- wf5 {"body_sha": "7cbd9cc3f9f3d29c64770d7c3f5922d74dd118a3b5b889b3f2b78bcbbf73ba73", "commit": "276cec058ebc5dcee39ff23e5a1cc20ce5b0607b", "dispatch": "ses_wf502highebodych314instru8da517c35a12", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r14-7566b399/artifact/body-ch34-8cb8e6ec.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r14-7566b399/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r14", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §3.0 缩写表 `RamAuthority` 行 — 定义节写 §3.7/§4.5，但 §3.7 全节没有出现这个名字，按表跳到 §3.7 的读者会落空。最小修法：改为 §4.1/§4.5（两处实际使用）。依据: §3.0, §3.7, §4.5
- [P3] §3.2 末段 — 「调用方必须在第一个 `Err` 上短路」在同一段说了两遍，末句只多出「否则仍会继续遍历坏镜像」。最小修法：把后果并进首句，删去末句。依据: §3.2
- [P3] §4.5（4.5.1 的第二段） — 括注再次列出三架构跳转写法（`br {entry}` / `jr {entry}` / stub）却写「不再重复」，与上一段重复。最小修法：删去括注里的三种写法，只留「跳转写法见本节上段」。依据: §4.5

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（Rust 设计决策）、code:§Ch3. 决策清单；章首段陈述设计选择，M-1–M-11 都有节落点。
- §3.0 OK — 对照 outline-ch34:§本质 / 大纲原则；问题入口、阅读基础与缩写表齐备。
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F1；三种形态与双基址逐项对上。
- §3.2 OK — 对照 outline-ch34:§3.2、fact:fact#F4；解析器边界与入口归属齐。
- §3.3 OK — 对照 outline-ch34:§3.3、fact:fact#F3；栈顶公式与两个前提齐。
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单；`HugePages` 与 `split_huge` 归位。
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch2. 四条不变量；2 MiB 收口与链接期 ASSERT 齐。
- §3.6 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约；J3 的建表次序与反序后果齐。
- §3.7 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约；Safety 三条与表行对得上。
- §3.8 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约；两条接收路径的分工清楚。
- §失败现场： OK — 对照 outline-ch34:§3.1、§3.2；给出一条可复算的失败与两条复算命令。
- §小结 OK — 对照 outline-ch34:§构件声明；§3.1–§3.8 逐节回收。
- §术语 OK — 对照 outline-ch34:§构件声明；自举根、成对跳转、跨距收口在列，LMA/VMA 由 §3.0 缩写表承担。
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明；章首段陈述实现顺序。
- §4.0 OK — 对照 §4、outline-ch34:§Ch4 大纲（实现详解）；两条真实入口与阅读基础齐。
- §4.1 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放；符号对账与三份 `AT()` 算式齐。
- §4.2 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4；解析、校验、摆放三段齐。
- §4.3 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量；Step 1–4 与 2b/2c 齐。
- §4.4 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch4. 衔接声明；三架构指令差异收在同一契约下。
- §4.5 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照；四条路径、状态表与五行架构表齐。
- §4.6 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F2、fact:fact#F3；C 启动顺序与阶段表齐。
- §小结 OK — 对照 outline-ch34:§构件声明；三条把 J1–J4 收到脚本、根与跳转三处。
- §术语 OK — 对照 outline-ch34:§构件声明；建根、`enable`、additive 阶段、`kmain` 四个主线词在列。

## Probes
- 新概念清单: Ch3 依次引入三种链接形态与 LMA/VMA、自建 ELF 解析器的错误分类、派生栈顶与引导栈、`HugePages` 扩展能力、2 MiB 收口与链接期 ASSERT、建根 Step 1–4（含 2b/2c）、`HigherHalf` 契约、两条接收路径；Ch4 复用同一组并新增 `BootWindows` 容量、`plan_kernel_mapping` 阶梯、`KernelLayout` 与 `KernelLoadResult` 的分层、`ValidatedKernelImage`、三架构跳转指令与 `delta`。
- 依赖图: §3.3（栈顶）依赖 §3.5（收口）；§3.5 依赖 §3.4（大页阶梯）；§3.6（建根）依赖 §3.1–§3.5；§3.7（跳转）依赖 §3.3 与 §3.6；§3.8 是 §3.6/§3.7 在接收侧的合流；§4.x 逐节复用对应的 §3.x。
- 节序建议: 保持现状 §3.1→§3.8。§3.3 对 §3.5 的前向依赖由 §3.5 就地展开回收；若交换两节，会打断「栈顶→为什么必须收口」的动机链。
- 掌握物对账: Ch3 小结四条覆盖 §3.1–§3.8；Ch4 小结三条覆盖 §4.1–§4.5 的主线。
- 三架构对照: §3.1 的两种 `AT()` 写法后点明「同一条不变量」；§3.6 的 Step 2b/2c 行点明「设备窗口在换地址空间后仍须可访问」；§4.4 开头「三份实现做同一件事，指令不同」；其余并列处（§3.5 档位表、§4.5 的架构表）以同一组问题作列、以共同收敛点收束。
- 未落地前置: §4.0 的阅读基础列了 §3.4–§3.6，却没有 §3.3（栈顶派生）与 §3.8（两条接收路径）；§4.4 的 `kern_stack_top` 与 §4.5 的 resume/direct 分流直接用到它们。

SUBAGENT WORK END
