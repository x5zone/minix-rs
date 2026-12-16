<!-- wf5 {"body_sha": "8f457eb6bd28cd29d1705e3bf27395002c974261d93fa065b587d32da553db5a", "commit": "7c620704f9a4c1a776e7945efd6b70eebff1b0a8", "dispatch": "ses_wf501bootoutline01instru8318931d3c72", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch6/r01-17e2e1a1/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r01", "rules": "cfea16e1578182cf", "unit": "outline-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §6.1 — 「讲什么」只有「两种裸串口写法、阶段路标与判据」三个名词，没有可检查的问法、具体输出或失败形态，读者无法据此确认分界。 — 补一张「阶段 → 串口输出/路标 → 能证明 → 不能证明」的表，并点名两种写法各用在哪个阶段。 — 依据: §6.1, §本质 / 大纲原则
- [P1] §6.1 — 锚点 `minix3/minix/kernel/main.c:cstart` 是交接完成后的初始化函数（fact#F3 已把它的内部记为 03 篇的范围），不支持「先确认分界再谈其它诊断」。 — C 侧改锚 `pre_init`/`kmain` 的串口与参数路径；EBS 分界注明它落在跨镜像 UEFI 发送侧的设计位置。 — 依据: §6.1, fact:fact#F3, code:§Ch4. 衔接声明
- [P1] §6.2 — 「哪一路 panic」一路也没有列：没有 panic 点、消息原文或「能定位到交接」的判据，只有一个方向。 — 列 2–3 条 panic（消息、触发条件、由哪条不变量拒绝、发生在交接前还是交接后）。 — 依据: §6.2, code:§Ch2. 四条不变量
- [P1] §6.3 — 「四条不变量」没有说明是哪一组（设计侧 D-I1–D-I4、接收侧 I1–I4，fact#F2 另有 C 侧四条），三类现象也没有给出各自的映射答案。 — 明确引用哪一组编号，并给「来源缺失/区间非法/交接后数据错」各一条映射。 — 依据: §6.3, code:§Ch2. 四条不变量, fact:fact#F2
- [P1] §6.4 — 没有一条命令、环境或预期输出，只有承诺；本单元约束要求命令/环境/预期可复现（C1.5），而 `kmain` 锚点至多能支撑预期输出的一小部分。 — 给出命令清单（命令、运行环境、预期输出、能证明/不能证明），锚点改到脚本或串口输出所在代码。 — 依据: §6.4, code:§Ch4. 衔接声明
- [P2] §6.5 — 两个反例只有标题（只看路标不看分界、把 SKIP 当失败），没有给出错在哪、正确判据是什么；「SKIP」在本章大纲也没有定义出处。 — 每条反例写成「现象 → 误判 → 正确判据」，并注明 SKIP 来自哪一节或哪条命令。 — 依据: §6.5, §6.1
- [P2] §构件声明 — 术语候选只给定义没给「为何需要」，小结声明「不需要」的理由（路由表不是可带走的结论）又与各节「学会什么」（如先确认分界、不把绿色输出误读成全链通过）相矛盾。 — 每个术语补一句「为何需要」；小结改为「需要」并写一句能带走的结论，或说明这些「学会什么」为何不算结论。 — 依据: §构件声明, §6.1
- [P2] §本质 / 大纲原则 — 只写了读法（按现象查、命令要说证明边界），没有写出本章的现象域（EBS 前后、panic、载荷字段）和读者读完应获得的主线，任何诊断章都可以套用。 — 补一句主线：从现象定位到交接的哪个阶段、哪条不变量。 — 依据: §本质 / 大纲原则, §Ch6 大纲
- [P2] §01-boot-shim-bootstrap — Ch6 大纲 — 没有章末掌握物：五节都有「学会什么」，但全章没有收束成读者离开时必须能做的几条判断。 — 在章末加 3–5 条掌握物（例如：给定一条串口行判断在 EBS 前/后；给定一个 panic 判断是否指向交接；给定一条命令判断它不能证明什么）。 — 依据: §01-boot-shim-bootstrap — Ch6 大纲, §Ch6 大纲

## Verdicts
- §01-boot-shim-bootstrap — Ch6 大纲 OPEN — 依据: §Ch6 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OPEN — 依据: §本质 / 大纲原则, §Ch6 大纲
- §构件声明 OPEN — 依据: §构件声明, §6.1
- §Ch6 大纲 OK — §6.1, §6.5
- §6.1 OPEN — 依据: §6.1, fact:fact#F3
- §6.2 OPEN — 依据: §6.2, code:§Ch2. 四条不变量
- §6.3 OPEN — 依据: §6.3, code:§Ch2. 四条不变量
- §6.4 OPEN — 依据: §6.4, code:§Ch4. 衔接声明
- §6.5 OPEN — 依据: §6.5, §6.1
- §审查 OK — §01-boot-shim-bootstrap — Ch6 大纲, §Ch6 大纲

## Probes
- 前置缺口: §6.1（锚点 minix3/minix/kernel/main.c:cstart）— C 侧没有 EBS 概念，本章要讲的 EBS 分界只能来自设计（code:§Ch4 的 pair_and_classify），大纲没说明这一点，读者会以为分界在 C 代码里。
- 依赖图: §6.1（分界/路标）→ §6.2（panic 路径）→ §6.3（失败模式→不变量）→ §6.4（命令）→ §6.5（反例）；后节没有用到本节之前未讲的概念，§6.3 的「四条不变量」来自更早的 Ch2。
- 结构判定: 检查过的最强风险是 §6.4 的可复现性：没有命令与预期输出，C1.5 无法落实，诊断章会退化成经验描述。
- 三架构: 行内已点明 §6.1/§6.4 的固件路径不同而判据与失败归因同一，语义同一成立。
- 回读: §6.1 的 cstart 锚点与 EBS 分界对不上；§6.5 的 SKIP 需要出处。

SUBAGENT WORK END
