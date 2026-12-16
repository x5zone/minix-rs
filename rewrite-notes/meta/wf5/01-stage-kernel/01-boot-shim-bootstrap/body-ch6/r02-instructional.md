<!-- wf5 {"body_sha": "b7192b16bb4d4ad3ceb13cc4ea95971c94a9fad066f692d1a726d13830af0f67", "commit": "4ca97762f3dcc77cdefcd76b268a23222c913636", "dispatch": "ses_wf501bootbodych602instrua0589ea12015", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r02-b10501fc/artifact/body-ch6-3ebf1891.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r02-b10501fc/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r02", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P2] §6.1 — 判读摘要把 `kernel: v0`–`v4`、`kernel: step1+2 mappings ok` 与「第二组 `kernel: v0`」压在同一组行：「能证明」只对 step1+2 成立，且「第二组」先于下方里程碑表的定义出现，见到 `v4` 或第二组 `v0` 的读者会套错行。最小修法：按「第一组校验子步 / step1+2 建根 / `###` 之后的第二组」拆成三行，各行只写自己的能证明与不能证明。依据: outline-ch6:§6.1
- [P3] §6.3 — 「页表切换后取指故障」一行把 `CR2`（x86_64 页错误地址）与 `EPC`（riscv64 异常 PC）并列而不标架构，aarch64 读者拿不到对应寄存器。最小修法：逐寄存器标架构，aarch64 写「故障地址/异常 PC 寄存器（见 02 篇）」。依据: outline-ch6:§6.3

## Verdicts
- §6 OK — §6. 诊断, outline-ch6:§构件声明
- §6.1 OPEN — 依据: outline-ch6:§6.1
- §6.3 OK — outline-ch6:§6.3, code:§Ch2. 四条不变量
- §6.4 OK — outline-ch6:§6.4
- §6.5 OK — outline-ch6:§6.5, outline-ch6:§构件声明
- §6.2 RESOLVED — F-25780f064960 — "**shim 侧**（本节引文的 handler）：钩子检查必然落空，兜底信息是*无条件*行为"

## Probes
- 未落地前置: §6.2 用 `store_kernel_info`/`resume_additive` 定位诊断钩子注册点，六块落盘与委托链语义在 §4.5 展开，本节未回指。
- 概念链: EBS 分界 → 两种裸串口写法 → 里程碑路标（发送/接收）→ 阶段标签（子步 vs 完成）→ 四类 panic 入口 → D-I1–D-I4 映射 → 三层捕获 → 误读与重入反例 → 路由表。
- 节序建议: §6.1 的串口写法段可移到两表之后（先给路标清单，再解释写法差异）；其余节序与大纲一致。
- 三架构: 本章无新机制；§6.1 串口段与 §6.4 命令段按架构列实现差异，判据与失败归因同一。
- 工作记忆: §6.1 是本章最重的一段（两表 + 围栏 + 三段长文），摘要表已起减压作用；§6.2 钩子条目拆成两侧后可跟。

SUBAGENT WORK END
