<!-- wf5 {"body_sha": "3c6a9750c25a12bd32ce8353a8e36bc3bd9e992aef82b2e2e1962a762c6a0bb8", "commit": "c85f91b9f58992470be263dba32ec52ff67d5550", "dispatch": "ses_wf501bootbodych317navigabdbd1ffa3eb2", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r17-24754e5e/artifact/body-ch34-f459df14.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r17-24754e5e/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r17", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P1] §4.2 — 九动作表只列到动作 2，第 2 行只有三格且第三格是分类器说明，动作 3–9 与「产出/归属/失败出口」整段缺失。 — 按锚点代码补齐动作 3–9 的四列，把 `adjudicate`/`classify` 一段移到五步判据处。 — 依据: outline-ch34:§4.2, §4.1
- [P2] §3.4 — 小节从 §3.4.1 直跳 §3.4.3：缺 §3.4.2，两处正文引用落空，§3.4.3 所指 §3.4.1 的 wire 7→8 字节数变化也不存在。 — 恢复 §3.4.2 并归位换手内容（或改引用到实际小节），补写被引的 7→8 变化。 — 依据: outline-ch34:§3.4, §4.6
- [P2] §3.4（§3.4.1 中段） — 「下游要的是半开区间 `[register](…)、[alloc_pt_page](…)）；」一句断裂：半开区间没说完，反引号与右括号不配对。 — 补全半开区间句，把两个分配器链接放进完整句子。 — 依据: outline-ch34:§3.4

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单、fact:pre
- §3.1 OK — 对照 outline-ch34:§3.1、code:§Ch3. 决策清单、fact:pre
- §3.2 OK — 对照 outline-ch34:§3.2、code:§Ch1. 核心抽象、fact:fact#F1
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch2. 四条不变量、fact:fact#F5
- §3.4 OPEN — 依据: outline-ch34:§3.4, §4.6
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch4. 衔接声明
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch3. 决策清单
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch3. 决策清单
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.2 OPEN — 依据: outline-ch34:§4.2, §4.1
- §4.3 OK — 对照 outline-ch34:§4.3、code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OK — 对照 outline-ch34:§4.5、code:§Ch1. 核心抽象
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch4. 衔接声明
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F3
- §4.8 OK — 对照 outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 跳读点: §3.2.3.1 的 wire 偏移表与 §4.5 的落地区容量表——两张表都可单独跳读：先按分区/容量定位，再回查写入者。
- 结构判定: 两章都可用「标题 + 首段」建图；Ch4 章首给了阅读顺序，Ch3 靠各节首段自明。

SUBAGENT WORK END
