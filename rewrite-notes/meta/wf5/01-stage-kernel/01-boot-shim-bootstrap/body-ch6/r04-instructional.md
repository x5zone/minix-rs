<!-- wf5 {"body_sha": "a58dd1a044c765ef409b6b52a7d8ecc2fcca4d04d072a2573a299cb47460da14", "commit": "57fbafd6624bd3a18cf2125c0bea012254cfa19d", "dispatch": "ses_wf501bootbodych604instruadb086e2b582", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r04-0c078215/artifact/body-ch6-015281d9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r04-0c078215/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r04", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P3] §6.1 — x86_64 写法括注里的「LSR bit5」未展开，LSR 全章只此一处，读者无法确认它指线路状态寄存器。最小修法：写成「读 LSR（线路状态寄存器）bit5」。 — 依据: outline-ch6:§6.1
- [P3] §6.1 — raw_serial 的代码节选只标文件与函数、未标架构，而围栏里是 x86_64 的 out dx, al，读者可能当成三架构共用实现。最小修法：在节选标题补「x86_64 实现」。 — 依据: outline-ch6:§6.1
- [P3] §6.4 — 五脚本表预期输出里的 D-73 在本章未给任何解释，读者分不清它是裁决编号还是版本号。最小修法：括注一次（如「D-73 为 U-Boot 链裁决编号」），或把该段省略为 RESULT: PASS (… 6/6 markers …)。 — 依据: outline-ch6:§6.4

## Verdicts
- §6 OK — 对照 outline-ch6:§构件声明、outline-ch6:§本质 / 大纲原则；章首句、小结路由表、无失败对照、§6.5 边界说明均落地
- §6.1 OK — 对照 outline-ch6:§6.1、code:§Ch4. 衔接声明；EBS 分界、两种裸串口写法、里程碑表与三档读法齐备
- §6.2 OK — 对照 outline-ch6:§6.2；四条 panic 入口、固定缓冲与诊断钩子的理由齐备
- §6.3 OK — 对照 outline-ch6:§6.3、code:§Ch2. 四条不变量；D-I 映射与失败模式表齐备
- §6.4 OK — 对照 outline-ch6:§6.4；三层命令、五脚本表与各层边界齐备
- §6.5 OK — 对照 outline-ch6:§6.5；两类反例与现象→小节路由表齐备

## Probes
- 结构判定: §6.1→§6.5 与大纲同序，章末路由表收口；诊断章可按现象跳读，无顺序断裂。
- 新概念依赖: EBS 分界 → 裸串口两写法 → 里程碑/阶段标签 → panic 入口 → D-I 映射 → 三层命令；每节只引用已出现或前章概念。
- 未落地前置: §6.4 五脚本表的 D-73 在本章无定义（见 Findings 的 P3）；其余前置概念均在本章或前章有落点。
- 工作记忆: §6.1 判读摘要先于长里程碑表，长表可作参考件分段查；§6.4 命令与表分工，负荷可接受。
- 回读: §6.1 的 raw_serial 代码段后紧接三架构差异，读者需回读一次才能把 asm 与架构对上（见 Findings 的 P3）。

SUBAGENT WORK END
