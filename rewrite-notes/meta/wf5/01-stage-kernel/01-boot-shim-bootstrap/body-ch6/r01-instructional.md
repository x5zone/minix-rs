<!-- wf5 {"body_sha": "e02c0cee2a250bf33a914d72273cf067b9221e180d543e13d9a117ce1451d697", "commit": "e5ec4ce0aa0cde16547917637aed389e92f04c30", "dispatch": "ses_wf501bootbodych601instrueb4ef573dc9d", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r01-da942aac/artifact/body-ch6-e3300315.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r01-da942aac/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P2] §6.1 — 三架构串口段只并列 x86_64/aarch64/riscv64 三种实现，段内未点明「实现各异、语义同一」，共同语义只由前一段一句带过 — 段末补一句：三架构都往同一裸串口写字节，差别只在等待与补 `\r` — 依据: outline-ch6:§6.1, outline-ch6:§审查
- [P2] §6.1 — 里程碑表「适用路径」列混用 UEFI 发送路径、三条 v1 发送路径、两个直核面、v1 接收路径，集合关系要从表行反推 — 表前加一行路径族图例，说明三类路径的包含关系 — 依据: outline-ch6:§6.1
- [P3] §6.1 — 同一概念换名：章首「检查点」、表头「关键路标」、正文「里程碑清单」，且「路标」首次出现未定义 — 首用处定义「路标（脚本与内核打印的阶段标记）」，其余统一用「路标」 — 依据: outline-ch6:§构件声明
- [P2] §6.2 — UEFI 发送侧 panic 入口缺「交接前、EBS 前后都可能触发」的位置与不变量自述，其余三条都有，读者无法套用「交接前/后」判据 — 补一句位置与归因示例（如二次填充/预算失败属 D-I3） — 依据: outline-ch6:§6.2
- [P2] §6.2 — 诊断钩子一条塞三层：shim/内核两侧、直核/v1 两套注册点、未注册何时才是早期信号，工作记忆负荷过高 — 拆成「shim 侧」「内核侧」两条，或两行小表（侧/注册点/未注册含义） — 依据: outline-ch6:§6.2
- [P2] §6.4 — 第二、三层只给 riscv64 的 QEMU/GDB 会话，x86_64/aarch64 读者不知道哪些可沿用，与全章三架构范围不符 — 加一句适用范围：以 riscv64 为例，换 qemu-system-* 与固件参数，`-d`/`-s -S` 与断点名不变（架构那份由 cfg 互斥选出） — 依据: outline-ch6:§6.4
- [P2] §6.4 — 五条脚本的前置件、判定标签、退出状态写成约六百字连写文，且与上方 bash 注释重复，而这正是本章要查表的内容 — 改成表：脚本/前置件/判定标签/退出码，SKIP 含义作表注 — 依据: outline-ch6:§6.4
- [P2] §6.5 — panic 重入反例与 §6.2 末段几乎同文，违反大纲「与 §6.1/§6.2 回指，不重复」，本节新意只有「可重入」这一判据表述 — 压成一句回指 §6.2，只留可重入角度与边界句 — 依据: outline-ch6:§6.5
- [P3] §6 — 章首现象清单没有 panic 文本，章末路由表却把「出现 panic 文本」路由到 §6.2，按章首清单会漏掉整节 — 章首补「出现 panic 文本」或直接指到章末路由表 — 依据: outline-ch6:§本质 / 大纲原则

## Verdicts
- §6 OK — 对照 outline-ch6:§本质 / 大纲原则、outline-ch6:§构件声明
- §6.1 OPEN — 依据: outline-ch6:§6.1
- §6.2 OPEN — 依据: outline-ch6:§6.2
- §6.3 OK — 对照 outline-ch6:§6.3、code:§Ch2. 四条不变量
- §6.4 OPEN — 依据: outline-ch6:§6.4
- §6.5 OPEN — 依据: outline-ch6:§6.5

## Probes
- 未落地前置: §6.2 的 `StackWriter` 与 §6.1 的 `LSR bit5` 只在句中出现，本章未展开；若 Ch2/Ch4 已讲写缓冲与串口寄存器则成立，否则读者要回查。
- 结构判定: 现象优先的节序成立（6.1 路标 → 6.2 panic → 6.3 映射 → 6.4 命令 → 6.5 路由），无需换序。
- 回读: §6.1 里程碑表读完后要回读表前两段，才能把「适用路径」列与 EBS、两种串口写法对齐。

SUBAGENT WORK END
