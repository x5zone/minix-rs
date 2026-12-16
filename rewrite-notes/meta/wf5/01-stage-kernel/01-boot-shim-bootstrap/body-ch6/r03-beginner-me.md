<!-- wf5 {"body_sha": "c74c95d53bb08b8529decb9a412540dc4eb6cd295ad117496d56ee3a799013d6", "commit": "bd618657a7fba273c2276176eddf6a203ae3c0a0", "dispatch": "ses_wf501bootbodych603beginn6de02b122f3b", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r03-5a891e20/artifact/body-ch6-015281d9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r03-5a891e20/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P3] §6.1 — riscv64 串口段的锚点可见文本写成模块全路径 `minix_plat::riscv64::early_console::write_str`，不符合「可见文本只写符号名、路径在链接目标」，锚点解析器也把它当作 Type::method 而判不可解析（anchor-zero-check --json 的 unresolved 列表含此项）。最小修法：可见文本改为 `write_str`，路径留在链接目标。依据: outline-ch6:§6.1
- [P3] §6.3 — 「发送侧走完、接收端未起」行两次让读者「见 §6.1 末段」读三档停点，但三档读法在 §6.1 的「删掉 `[raw] entering kernel image v1` 这一行会怎样」一段，§6.1 末段实际是「已知诊断边界」，按指针跳转的读者找不到三档读法。最小修法：把指针改为该段的名字（或给该段加可引用标签）。依据: §6.3
- [P3] §6.3 — 「boot-shim 自身镜像被装载在 4 GiB 之上」行写「已由窗口断言覆盖（见 §5.5 的关闭记录）」，但 §5.5 的关闭记录表只有 memmap 覆盖与切页表入口两例，没有这条窗口断言，指针落空。最小修法：删去指针，或先把该窗口断言的关闭记录登记进 §5.5 再指。依据: §6.3

## Verdicts
- §6 OK — 对照 §6、§6.1
- §6.1 OK — 对照 §6.1、outline-ch6:§6.1
- §6.2 OK — 对照 §6.2、outline-ch6:§6.2
- §6.3 OK — 对照 §6.3、outline-ch6:§6.3
- §6.4 OK — 对照 §6.4、outline-ch6:§6.4
- §6.5 OK — 对照 §6.5、outline-ch6:§6.5

## Probes
- 未读懂处: §6.4「只用第三层（GDB）而不开 -d int 会怎样」只写 `epc`/`CR2`：aarch64 读者拿不到对应寄存器（FAR_EL1 故障地址、ELR_EL1 异常 PC）。
- 回读: §6.1 里程碑表的 `kernel: v0`–`v4` 行与 §6.3「发送侧走完、接收端未起」行需来回对照才凑得出三档停点。
- 结构判定: Ch6 结构齐全（章首使用说明、§6.1–§6.5、现象→小节路由表），无「失败对照」标题，围栏内命令与退出状态成对。

SUBAGENT WORK END
