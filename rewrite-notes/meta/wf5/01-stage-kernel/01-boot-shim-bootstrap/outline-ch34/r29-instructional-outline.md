<!-- wf5 {"body_sha": "1a55a3e64a45de40c2929fda03e317b41af7317afef48221930a88047dce1828", "commit": "f92d8f96304d66d805ad527a320487c833d8c6e9", "dispatch": "ses_wf501bootoutline29instru0c6a78efb5b1", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r29-dc73cdaa/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r29", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §4.9 — 讲什么 承诺「本节只给归章判据与三条内部边界条件」，实际只给了三条内部边界（wire 固定宽度、arena 一次性、`.bss` landing 一次性），没有可操作的归章判据；学会什么 却要求「把一个越界问题正确归章」，五字段不一致。 — 在 讲什么 中写明判据（如：改变 01 的载荷形状、来源覆盖或接收侧成对门 → 01；纯映射与页表 → 02；`kmain`/`cstart` 之后 → 03），或删去「归章判据」并明确回指 §4.7 的归属表。 — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 依据: §本质 / 大纲原则, code:§Ch1. 核心抽象, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明, fact:fact#F1
- §本质 / 大纲原则 OK — 依据: code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §构件声明 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch3. 决策清单
- §Ch3 大纲（设计决策） OK — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.1 OK — 依据: fact:fact#F4, fact:fact#F2, code:§Ch4. 衔接声明
- §3.2 OK — 依据: fact:fact#F1, code:§Ch1. 核心抽象, code:§Ch3. 决策清单
- §3.3 OK — 依据: code:§Ch1. 核心抽象, code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.5 OK — 依据: code:§Ch3. 决策清单
- §3.6 OK — 依据: fact:fact#F3, code:§Ch3. 决策清单
- §3.7 OK — 依据: code:§Ch2. 四条不变量
- §3.8 OK — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §Ch4 大纲（实现） OK — 依据: code:§Ch4. 衔接声明, fact:fact#F4
- §4.1 OK — 依据: fact:fact#F3, code:§Ch4. 衔接声明
- §4.2 OK — 依据: code:§Ch4. 衔接声明
- §4.3 OK — 依据: code:§Ch3. 决策清单, fact:fact#F1
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 依据: code:§Ch4. 衔接声明
- §4.4 OK — 依据: code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §4.5 OK — 依据: code:§Ch3. 决策清单
- §4.6 OK — 依据: code:§Ch3. 决策清单, fact:fact#F5
- §4.7 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, code:§Ch4. 衔接声明
- §4.8 OK — 依据: code:§Ch4. 衔接声明
- §4.9 OPEN — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明
- §审查 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则

## Probes
- 前置缺口: §4.9 的归章判据依赖 §4.7 的 01/02/03 归属表；本大纲 §4.9 明确「不重列」，若 §4.7 正文未落成表格，§4.9 的判据就无出处。
- 最强结构风险: §3.3 一节并联两条主线（双表语义与来源/权威），讲什么 是一整段，工作记忆负荷全篇最高；仍判成立：学会什么 已把每条主线拆成可检查问句（未预过滤、伪造 authority、reg 长度、tag 1），教学要点 也给了「表语义 → 逐字节对账 → id 别名 → authority/tag」的讲解顺序，正文可按此分小节展开。

SUBAGENT WORK END
