<!-- wf5 {"body_sha": "65b65d4892dfa1112add1262bbf8098bd4cd588eab0b980a246b7efdc2d2f569", "commit": "bd618657a7fba273c2276176eddf6a203ae3c0a0", "dispatch": "ses_wf501bootbodych603instruc789489a188e", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r03-5a891e20/artifact/body-ch6-015281d9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r03-5a891e20/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P2] §6.4 — 三层分工只写第一层回答「哪一步没走到」，没有像大纲要求的那样点明第一层不证明真实硬件与覆盖范围外路径；按现象直接翻到 §6.4 的读者会把脚本 PASS 读成全链通过。最小修法：在第一层 bullet 末尾补「第一层不证明真实硬件与覆盖范围外路径（同 §6.1 判读摘要）」。依据: outline-ch6:§6.4
- [P3] §6.2 — 第 3 条约束把 `raw_serial_line` 括注成「带 `\r` 补全与发送侧等待」，与 §6.1 的三架构说明不一致（aarch64 上两个函数共用节流发射器，riscv64 的等待与否由 SBI 控制台决定）。最小修法：改成「带 `\r` 补全；等待行为按架构，见 §6.1」。依据: §6.1, §6.2
- [P3] §6.4 — 第三层命令用 `gdb-multiarch`，但「运行环境前提」与五条脚本表都没有列它，干净宿主上会在第三层直接 command not found。最小修法：在运行环境前提补 `gdb-multiarch`（或说明它与 `gdb` 的对应）。依据: §6.4

## Verdicts
- §6 OK — 依据: §6；对照 outline-ch6:§Ch6 大纲，章首使用说明与章尾路由承诺成立。
- §6.1 OK — 依据: §6.1；对照 outline-ch6:§6.1，EBS 分界、里程碑表、三档读法与三架构串口说明齐备。
- §6.2 OK — 依据: §6.2；对照 outline-ch6:§6.2，四条 panic 入口与识别判据齐备（仅余 P3）。
- §6.3 OK — 依据: §6.3；对照 outline-ch6:§6.3，D-I 映射、失败模式表与 C 原作两行对照齐备。
- §6.4 OPEN — 依据: outline-ch6:§6.4（第一层缺「不证明真实硬件与覆盖范围外路径」）
- §6.5 OK — 依据: §6.5；对照 outline-ch6:§6.5，两类反例、边界与现象路由表齐备。

## Probes
- 概念图: EBS 分界 → 两段里程碑 → 阶段标签 → panic 入口 → D-I 映射 → 失败模式表 → 三层命令 → 反例/路由表；后节只依赖前节，无回环。
- 节序: 与大纲 §6.1–§6.5 一致；§6.3 先于 §6.4 使失败模式表的「下一步确认」列有落点，不建议调整。
- 结构判定: 大纲「构件声明」核对：小结以 §6.5 路由表落地（粗体标签，机械 TR-5 仅因无标题报 WARN）；无「问题入口」标签、无术语表；§6.3 用「典型失败模式」，未以旧名保留失败对照。
- 未落地前置: §6.4:`cp <OVMF_VARS.fd> vars-x86.fd` 等固件文件只给占位符，取得方式指向 §7.4，不在本章落地。

SUBAGENT WORK END
