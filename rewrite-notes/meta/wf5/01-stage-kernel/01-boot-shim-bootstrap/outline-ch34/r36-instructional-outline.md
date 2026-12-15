<!-- wf5 {"body_sha": "11542548ad37aeb64b3b0ff9927e2a7499fa61426e18a05a125b04c948575cc7", "commit": "754d0b4663933b8f29447e52f2b6e500a3170946", "dispatch": "ses_wf501bootoutline36instrueae3ca27d748", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r36-159bfcea/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r36", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P2] §4.8 — 学会什么要求「能说出 DM 解决什么问题」，但讲什么只写了 01/02 的边界，全节没有说明直接映射是什么、为什么需要它。 — 在讲什么首句补一句 DM 的用途：把物理内存映射进固定的高半区窗口，内核不必逐段建映射即可访问物理地址；随后再讲 01/02 边界。 — 依据: §4.8, §4.1

## Verdicts

- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — §本质 / 大纲原则, code:§Ch1. 核心抽象
- §本质 / 大纲原则 OK — fact:fact#F1, code:§Ch1. 核心抽象
- §构件声明 OK — §Ch3 大纲（设计决策）, §Ch4 大纲（实现）
- §Ch3 大纲（设计决策） OK — code:§Ch3. 决策清单
- §3.1 OK — fact:fact#F4, code:§Ch1. 核心抽象
- §3.2 OK — fact:fact#F1, code:§Ch3. 决策清单
- §3.3 OK — code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §3.5 OK — code:§Ch3. 决策清单
- §3.6 OK — code:§Ch3. 决策清单, fact:fact#F3
- §3.7 OK — code:§Ch2. 四条不变量
- §3.8 OK — code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — code:§Ch4. 衔接声明
- §4.1 OK — code:§Ch4. 衔接声明
- §4.2 OK — code:§Ch4. 衔接声明
- §4.3 OK — code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — code:§Ch4. 衔接声明
- §4.4 OK — code:§Ch2. 四条不变量
- §4.5 OK — code:§Ch2. 四条不变量
- §4.6 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §4.7 OK — fact:fact#F1, fact:fact#F2, fact:fact#F3
- §4.8 OPEN — 依据: §4.8, §4.1
- §4.9 OK — code:§Ch4. 衔接声明
- §审查 OK — §本质 / 大纲原则, fact:fact#F3

## Probes

- 前置缺口: §3.7 → §4.1：门链一节直接使用 `arch_boot_finish`、`kmain` 等接收侧名字，接收链到 §4.1/§4.7 才展开；写正文时在首次出现处补一句回指。
- 最强结构风险: §3.2.1 同时承载四条不变量、四个类型、嵌套关系与 C 字段台账，工作记忆负荷全篇最高；仍判可接受，因为它显式分三段、教学要点给了「先反例后台账」的顺序，且没有必须靠后节才能理解的依赖倒置。
- 工作记忆: §3.3 次高，但讲什么已分「两张表 / 来源与权威」两条主线，教学要点给出四步顺序。
- 构件声明: 四项逐条看过：章首句是角色句而非同义反复；小结指名「Ch4/Ch5/Ch6 不重述」；术语候选每条带理由；失败对照 Ch3=§3.8、Ch4=无（§4.3A 的验证覆盖表已声明不计入）。
- 三架构: §3.3 与 §3.6 各有一行，均给出「实现各异、语义同一」的结论，不是三种机制并列。
- 概念依赖: Ch3 3.1→3.8、Ch4 4.1→4.9 的主干无倒置；跨章前向引用（§3.7→§4.1、§4.4→§4.5）只命名概念、不要求先懂细节。
- 掌握物: Ch3 小结在 §3.8 回收 D-I1–D-I4 与门链；Ch4 小结在 §4.9 回收边界与归属。
- 结构判定: 24 个位置中仅 §4.8 有阻断级发现（P2），其余结构成立。

SUBAGENT WORK END
