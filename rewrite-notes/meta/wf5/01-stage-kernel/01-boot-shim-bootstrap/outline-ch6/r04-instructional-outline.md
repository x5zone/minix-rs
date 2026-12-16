<!-- wf5 {"body_sha": "20966e775955ab19d5a53b4b419f82cbd53f612dd4f33d89b189b0887a7f7e69", "commit": "303fc1f2021f764f6287ac30d678bed8c28e7edf", "dispatch": "ses_wf501bootoutline04instru721ad27223b4", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch6/r04-042f9f48/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r04", "rules": "cfea16e1578182cf", "unit": "outline-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §6.1 — EBS 分界句只说「EBS 前是固件控制台、EBS 后改用裸串口」，而 §6.2 ① 的 panic 在 EBS 前也走裸串口，读者可能在固件控制台找 panic 输出。 — 在 §6.1 分界句后补半句「panic 路径例外：无论 EBS 前后都走裸串口（见 §6.2/§6.5）」。 — 依据: §6.1, §6.2, code:§Ch4. 衔接声明
- [P3] §6.2 — 诊断钩子一处写「直核路径未注册才是早期 panic 信号」，§6.5 又写正确路径是「可选诊断钩子」，两处的「可选」口径不一致。 — 把「可选」限定为「panic 处理器只在钩子已注册时调用它」，并保留两侧注册责任的差别（shim 侧未注册是常态，直核路径未注册说明还没走到注册点）。 — 依据: §6.2, §6.5

## Verdicts
- §01-boot-shim-bootstrap — Ch6 大纲 OK — §本质 / 大纲原则, §构件声明, §Ch6 大纲, §审查
- §本质 / 大纲原则 OK — §01-boot-shim-bootstrap — Ch6 大纲, §Ch6 大纲
- §构件声明 OK — §01-boot-shim-bootstrap — Ch6 大纲, §6.1, §6.5
- §Ch6 大纲 OK — §01-boot-shim-bootstrap — Ch6 大纲, §6.1, §6.2
- §6.1 OK — §01-boot-shim-bootstrap — Ch6 大纲, code:§Ch4. 衔接声明
- §6.2 OK — code:§Ch2. 四条不变量, fact:fact#F2
- §6.3 OK — code:§Ch2. 四条不变量, fact:fact#F2
- §6.4 OK — code:§Ch4. 衔接声明, §审查
- §6.5 OK — §6.1, §6.2
- §审查 OK — §6.1, §6.4

## Probes
- 前置缺口: 无；八件必读全部读到（任务说明、brief、L0、outline-review、style、被审大纲、design、fact），覆盖率 100%。
- 结构判定: 最强风险是 §6.5 的两条锚点只覆盖 panic 重入、不覆盖「误读路标」；仍成立因为 §6.5 教学要点明确回指 §6.1/§6.2，误读判据的锚点由 §6.1 的 boot_stage 承担。
- 依赖边: §6.1 → §6.2（裸串口写法在 §6.1 建立、§6.2 的 panic 输出使用它）；§6.4 → §6.5（SKIP 在 §6.4 定义、§6.5 的反例使用它）。
- 工作记忆: §6.1 同时承载 EBS 分界、两种串口写法、里程碑表与三档停点，负荷偏高；写作时需分组展开，不能一段到底。
- 三架构: §审查 的「实现各异、语义同一」落在 §6.1 的路标与 §6.4 的命令上；共同语义是同一组判据、不同固件路径。

SUBAGENT WORK END
