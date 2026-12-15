<!-- wf5 {"body_sha": "21ea7050c52889c5f366b5329b22f87a6d232fbcb2ab9802820a880fc78d16b1", "commit": "30653e6500d77720212dcf536ab18a498a7abcda", "dispatch": "ses_wf501bootoutline04reader3e166a32273e", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch5/r04-1acdca13/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r04", "rules": "cfea16e1578182cf", "unit": "outline-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §5.2 — 「source-order pin」以英文短语直接嵌在中文句子里，没有中文解释，读者不知道它指「按源码次序钉住调用顺序的宿主测试」 — 最小修法：首次出现处改写为「按源码次序钉住调用顺序的宿主测试（source-order pin）」 — 依据: §5.2, §5.5
- [P3] §5.4 — 「bootmarks」未释义，也未登记进 §构件声明 的术语候选，读者不知道它指 shim 与内核在串口打印的路标行 — 最小修法：首次出现处加一句释义，或在术语候选登记「bootmarks：shim 与内核的串口路标行」 — 依据: §5.4, §构件声明

## Verdicts
- §01-boot-shim-bootstrap — Ch5 大纲 OK — 对照: §本质 / 大纲原则, §构件声明, §Ch5 大纲, §审查
- §本质 / 大纲原则 OK — 对照: §Ch5 大纲, §5.1, §5.2
- §构件声明 OK — 对照: §5.2, §5.4, §5.6
- §Ch5 大纲 OK — 对照: §5.1, §5.2, §5.3, §5.4, §5.5, §5.6
- §5.1 OK — 对照: §5.2, §5.3, code:§Ch2. 四条不变量, fact:fact#F2
- §5.2 OK — 对照: §5.1, §5.4, §5.5, code:§Ch4. 衔接声明
- §5.3 OK — 对照: §5.1, §5.2, code:§Ch2. 四条不变量
- §5.4 OK — 对照: §5.2, §5.5, code:§Ch4. 衔接声明
- §5.5 OK — 对照: §5.2, §5.4, code:§Ch4. 衔接声明
- §5.6 OK — 对照: §5.1, §5.2, §构件声明
- §审查 OK — 对照: §Ch5 大纲, §5.4

## Probes
- 盲重建: 本质=测试不证明代码正确，只逐条交代四条不变量各由什么证据支撑、什么证据不能支撑；重建结构=证据矩阵→宿主/真机/编译期边界→尚未覆盖的证明问题→真机门链→缺口四态→无效证据反例。
- 盲重建分歧: 无；重建节序与 §5.1→§5.6 一致，实际检验的依赖边是 Ch5.5 → Ch5.4。
- 依赖边: Ch5.5 → Ch5.4（四态的关闭证据必须引用门链里的具体门）；Ch5.4 → Ch5.2（先有宿主/真机/编译期的分类，才能说哪类结论归哪类门）。
- 节序对比: §5.1 / §5.2 / §5.3 / §5.4 / §5.5 / §5.6 的实际位置与依赖图重建一致，无分叉，分叉后果不适用。
- 读者问句 §5.1: 读到这里我以为已经知道「宿主测试」的定义了，但详细边界在 §5.2；章首术语候选已预备，判为可接受的前向引用。
- 读者问句 §5.2: 读到这里我以为已经知道真机门有哪些了，但门链要到 §5.4 才给；教学要点已明确延后，不判缺陷。
- 读者问句 §5.3: 读到这里我以为新推导的缺口会进入 §5.5 的四态表，但 §5.5 没有回指 §5.3；两者职责不同（新增问题 vs 已知缺口），不判缺陷。
- 读者问句 §5.4: 读到这里我以为 bootmarks 是前文解释过的术语，但全篇没有释义（见 Findings 的 P3）。
- 读者问句 §5.5: 读到这里我以为四态与 §5.2 的三类证据一一对应，实际靠例子对应；例子足以分辨，不判缺陷。
- 读者问句 §5.6: 读到这里我以为无效证据已经在 §5.1 的负向证据里讲过，§5.6 才区分「反例」与「冒充证据」，位置合理。
- 越界: 无；§5.6 明确不是设计失败对照，设计失败对照只在 Ch3；§审查 点明三架构「实现各异、语义同一」。
- 术语核对: §构件声明 已写明真机门含 QEMU 门（「需 QEMU/硬件的门」），不判缺陷。
- 结构判定: SOUND；检查过的最强结构风险是 §5.1 一节同时承载四条不变量与多组测试的工作记忆负荷，仍成立是因为每条不变量都配了具名测试与失败形态，读者可按行读。
- 未读懂处: 无。

SUBAGENT WORK END
