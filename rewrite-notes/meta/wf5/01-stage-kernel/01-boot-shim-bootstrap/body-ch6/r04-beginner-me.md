<!-- wf5 {"body_sha": "774807f2721568af1d006c254cc055068160cde9a3d1326ae554bfd20d65a5f6", "commit": "57fbafd6624bd3a18cf2125c0bea012254cfa19d", "dispatch": "ses_wf501bootbodych604beginn4889de5bf4b0", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r04-0c078215/artifact/body-ch6-015281d9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r04-0c078215/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r04", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P3] §6.4 — 裸 QEMU 围栏里的尖括号占位符在 bash 里会被当成重定向：`cp <OVMF_VARS.fd> vars-x86.fd` 报缺操作数，`file=<OVMF_CODE.fd>` 更直接是语法错误，初学者照抄必失败。最小修法：改成不带尖括号的占位（如先 `OVMF_VARS=/path/to/OVMF_VARS.fd` 再引用），或在「路径按发行版替换」后补一句「尖括号只是占位，不是重定向」。依据: §6.4
- [P3] §6.4 — 交互式 QEMU/GDB 的预期相抵：既写「交互运行需手动停止」又写「非 0=启动或参数失败」（手动停止也是非 0），第三层还写「QEMU 保持暂停」，而 `continue` 之后 QEMU 是在运行的、只在断点处停。最小修法：补一句「手动停止的退出码不算失败，以串口输出为准；`continue` 后 QEMU 运行到断点才停」。依据: §6.4

## Verdicts
- §6 OK — §6, outline-ch6:§Ch6 大纲
- §6.1 OK — §6.1, outline-ch6:§6.1
- §6.2 OK — §6.2, outline-ch6:§6.2
- §6.3 OK — §6.3, outline-ch6:§6.3, code:§Ch2. 四条不变量
- §6.4 OK — §6.4, outline-ch6:§6.4
- §6.5 OK — §6.5, outline-ch6:§6.5

## Probes
- 未读懂处: §6.1 里程碑表 `kernel: v0`–`v4` 行——五个子步、打印两次、「出现第二组才是接收端已开始跑」与直核面挤在同一格，第一遍抓不住判读顺序。
- 回读: §6.2「其余三条 panic 入口」段——编号从 ① 的 U-Boot 入口起，要回看上一段才知道本章第一条入口是 UEFI panic handler。
- 结构判定: 按现象查的顺序成立：§6.1 里程碑 → §6.2 panic → §6.3 失败表 → §6.4 命令 → §6.5 路由；章首使用说明与 §6.5 路由表首尾呼应。

SUBAGENT WORK END
