<!-- wf5 {"body_sha": "b7cf9f2ef7fb600a845befd286224ba00e45ec9c8c5de9a24865c1f4abdf47c5", "commit": "13f60c0ed04c05c0a5edf3bea7325cb52c7c45b8", "dispatch": "ses_wf501bootoutline02instrua98f0f0353fc", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch6/r02-4e948b9d/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r02", "rules": "cfea16e1578182cf", "unit": "outline-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §6.4 — 脚本退出码写成「非 0 为失败」，把 SKIP（脚本约定 exit 2）与失败混为一类，与 §6.5「把 SKIP 当失败」的反例以及五条脚本各自的 0=PASS/1=FAIL/2=SKIP 约定矛盾。最小修法：改成「退出 0 为通过、1 为失败、2 为 SKIP（宿主兼容缺口，看原因，不当失败）」。依据: §6.4, §6.5
- [P3] §6.1 — 「第二组 `kernel: v0`」里的「第二组」悬空：前文没有出现第一组，读者不知道分组依据。最小修法：写成「交接后内核侧：`kernel: v0` 与 `### minix-rs kernel-image: resuming high-half boot…`」，或先点名第一组是 shim 侧路标。依据: §6.1

## Verdicts
- §01-boot-shim-bootstrap — Ch6 大纲 OK — 对照: §本质 / 大纲原则, §构件声明, §Ch6 大纲, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明, fact:fact#F2, fact:fact#F3
- §本质 / 大纲原则 OK — 对照: §01-boot-shim-bootstrap — Ch6 大纲, §Ch6 大纲
- §构件声明 OK — 对照: §01-boot-shim-bootstrap — Ch6 大纲, §本质 / 大纲原则
- §Ch6 大纲 OK — 对照: §6.1, §6.2, §6.3, §6.4, §6.5, fact:fact#F2, fact:fact#F3
- §6.1 RESOLVED — F-01aa3aa02fab — "「阶段 → 串口输出/路标 → 能证明 → 不能证明」的表"
- §6.1 RESOLVED — F-40bf87267a15 — "`os/boot-shim/src/ebs_pair.rs:pair_and_classify`；`os/boot-shim/src/lib.rs:raw_serial`"
- §6.2 RESOLVED — F-78835b393abb — "三条 panic 入口，逐条给消息、触发点、对应不变量与交接前后位置"
- §6.3 RESOLVED — F-fbb2ff6e5456 — "本章统一引用设计侧 D-I1–D-I4（与 §1.2 接收侧 I1–I4 编号独立）"
- §6.4 RESOLVED — F-b860d67f241a — "环境前提：宿主 Linux，QEMU 三架构"
- §6.4 OPEN — 依据: §6.4, §6.5
- §6.5 OK — 对照: §6.1, §6.2, §6.3, §6.4
- §审查 OK — 对照: §Ch6 大纲, §6.5

## Probes
- 前置缺口: §6.2 首次出现 D-I2/D-I4 与「诊断钩子」，而「本章统一引用设计侧 D-I」的编号说明到 §6.3 才给出。
- 最强结构风险: §6.1 一张表同时承载五条启动路径与四个字段，工作记忆负荷最高；但每行强制写「不能证明」，且 §6.5 只按现象路由，故结构仍成立。
- 回读: §6.5 的路由表依赖 §6.1 的路标、§6.2 的 panic 文本、§6.3 的失败映射与 §6.4 的命令选择，四节都在它之前，依赖方向正确。

SUBAGENT WORK END
