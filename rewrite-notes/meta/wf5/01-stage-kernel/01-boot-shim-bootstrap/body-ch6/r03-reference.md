<!-- wf5 {"body_sha": "b8d72db61dcd85710b62a8683c54c6fcc4dcce79885df288fc66792d24a12d02", "commit": "bd618657a7fba273c2276176eddf6a203ae3c0a0", "dispatch": "ses_wf501bootbodych603refereda4e460c9586", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r03-5a891e20/artifact/body-ch6-015281d9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r03-5a891e20/reference.prompt.md": 1.0}, "role": "reference", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P3] §6.1 — 早期控制台锚点的可见文本写成模块全路径 `minix_plat::riscv64::early_console::write_str`，不是符号名，`anchor-zero-check` 也把它列为不可解析锚点。最小修法：改成 `[write_str](os/plat/src/riscv64/early_console.rs)`，模块限定留在正文。依据: outline-ch6:§6.1
- [P3] §6.3 — 「发送侧走完、接收端未起」一行两处写「见 §6.1 末段」，而 §6.1 末段讲 PE/CR3 间隙，三档读法在它之前两段，跳转落点不准。最小修法：改指「§6.1 的三档读法段」（`删掉 [raw] entering kernel image v1 这一行会怎样` 那段）。依据: §6.1

## Verdicts
- §6 OK — 对照 outline-ch6:§Ch6 大纲、§6.1、§6.5：章首使用说明与现象→小节路由表齐备。
- §6.1 OK — 对照 outline-ch6:§6.1、§6.3：里程碑表逐行给适用路径；锚点 P3 见 Findings，不影响可查性结论。
- §6.2 OK — 对照 outline-ch6:§6.2、§6.5：四条 panic 入口的消息、触发点与交接前后位置齐备。
- §6.3 OK — 对照 outline-ch6:§6.3、§6.4：现象→D-I 映射与失败模式表齐备。
- §6.5 OK — 对照 outline-ch6:§6.5、§6.1：两类反例与路由表齐备。
- §6.4 RESOLVED — F-b8266ccec66a — "宿主 Linux、在仓库根执行；QEMU 三架构可用"

## Probes
- 缺数字: §6.4 三层命令的耗时与日志量级——`-d mmu` 只说「与 `-d int` 不在一个数量级」，没有 MB 或分钟级参照，选层时无法预估开销。
- 结构判定: Ch6 结构判据齐备：章首使用说明（TR-0）、bash 命令围栏、§6.5 现象→小节路由表（TR-5）。

SUBAGENT WORK END
