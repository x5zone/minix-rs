<!-- wf5 {"body_sha": "0a4f404cf84adb9dcbbc10def0e74cad54e4ceb7447d37f032a58191e2ed562a", "commit": "e5ec4ce0aa0cde16547917637aed389e92f04c30", "dispatch": "ses_wf501bootbodych601beginn77aa62890629", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r01-da942aac/artifact/body-ch6-e3300315.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r01-da942aac/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P0] §6.1 — 里程碑表「位置」列的锚点不合规，且两处手写行号与源码不符：arena 打印实际在 uefi_helpers.rs:1211–1217（文中写 1251–1256），entering scheduler 实际在 lib.rs:5242（文中写 5238）；另有多处可见文本是路径而非符号名（如 `[os/kernel/src/lib.rs](os/kernel/src/lib.rs)`）。最小修法：位置列统一写成 `[symbol](path)`（如 `[prepare_and_enter_kernel_image](os/boot-shim/src/uefi_helpers.rs)`、`[switch_to_user](os/kernel/src/lib.rs)`），删掉手写行号。依据: outline-ch6:§6.1, code:§Ch4. 衔接声明
- [P2] §6.1 — 「v1」在同一节里指两件事：`kernel: v1` 是 boot_validate_and_prepare 的子步路标，而「v1 发送路径」「v1 接收路径」指 handoff v1 协议，同一行里并置（「v1–v3 是中间阶段……v1 路径上，这组打印两次」）会让初学者分不清。最小修法：子步一律写 `kernel: vN`，交接路径一律写「交接 v1」。依据: outline-ch6:§6.1, code:§Ch3. 决策清单
- [P2] §6.2 — 四条 panic 入口里只有 validate_view 标了 D-I2/D-I4，UEFI 发送侧与接收侧两条没有给出对应不变量，U-Boot 一条只说「不变量随触发点」，读者无法从 panic 文本归因。最小修法：每条入口补一句对应哪条 D-I*（大纲的例子：二次填充与预算失败属 D-I3）。依据: outline-ch6:§6.2
- [P2] §6.4 — 五条脚本的前置件、判定标签与退出状态挤在同一个长段落里，初学者难以逐脚本对照，也容易漏掉 SKIP 与 FAIL 的差别。最小修法：拆成每条脚本一行或一张表（脚本、前置件、判定标签、退出状态）。依据: outline-ch6:§6.4
- [P2] §6.5 — panic 重入段与 §6.2 末段几乎逐句重复（第二次故障、消息被覆盖、只走裸串口），大纲要求「回指不重复」。最小修法：压成一句回指 §6.2，只保留「正确路径 = 固定栈缓冲 + raw_serial_line + 可选钩子」与「是否可重入」这个判据。依据: outline-ch6:§6.5
- [P3] §6.1 — 「路标」是本章核心术语，但首次出现（表头「关键路标」）没有行内定义。最小修法：首次出现处补一句「路标：脚本与内核打印的阶段标记」。依据: outline-ch6:§6.1
- [P3] §6.2 — 「超出 256 字节丢弃尾部而不是截断格式化过程」两种说法读者分不出差别，引用的注释「诊断信息截断好于静默」也只说明要好于静默。最小修法：直接写缓冲满后读者会看到什么、不会看到什么，用一句具体行为代替对比。依据: outline-ch6:§6.2
- [P3] §6.3 — 节号写法不一致：本节「见 6.4」「6.4 给三层」与 §6.4 的「（6.1）」都漏了 §，与全文 §N.M 的写法不一致。最小修法：统一写成 §6.4、§6.1。

## Verdicts
- §6 OK — §6, outline-ch6:§构件声明
- §6.1 OPEN — 依据: §6.1, outline-ch6:§6.1
- §6.2 OPEN — 依据: §6.2, outline-ch6:§6.2
- §6.3 OK — §6.3, outline-ch6:§6.3
- §6.4 OPEN — 依据: §6.4, outline-ch6:§6.4
- §6.5 OPEN — 依据: §6.5, outline-ch6:§6.5

## Probes
- 未读懂处: §6.1 里程碑表 v0–v4 行：`v1–v3 是中间阶段` 与 `v1 路径上，这组打印两次` 里的两个 v1 不是同一件事，需要回读。
- 回读: §6.2 诊断钩子段一句话跨三层（两侧 .bss、两侧注册点、判据），第二遍才顺。
- 可删句: §6.1 末段 step1+2 整段与本节中段末句重复，可并成一段。
- 外部知识缺口: §6.1 的 LSR bit5 与末段的 PE/CR3 未展开，读者要自带 x86 串口与分页知识。
- 缺口: §6.4 第二层只给 riscv64 的 -d int 命令；x86 页错误要看 CR2，读者得自己把 -d int 加回 x86 命令。
- 结构判定: Ch6 的使用说明开篇与现象→小节路由表齐全，命令围栏带 EXPECT 标注。

SUBAGENT WORK END
