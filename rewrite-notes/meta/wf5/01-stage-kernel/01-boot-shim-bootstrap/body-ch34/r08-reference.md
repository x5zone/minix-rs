<!-- wf5 {"body_sha": "68bd09521781e98f5dbfd74cc19265c3fe12de0a3d3ab8e8ab77d140d9eb8892", "commit": "0d1a237fc0cf051cc67a720e1d8d802c9941f36a", "dispatch": "ses_wf501bootbodych308refere06882ffeff74", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r08-14915c16/artifact/body-ch34-756420ef.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r08-14915c16/reference.prompt.md": 1.0}, "role": "reference", "round": "r08", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §3.2 — 设计侧不变量 I1–I4 在 §3.2 承诺「定义见 §3.2.1」，但 §3.2.1 通篇没有定义；全章唯一给出名字与内容的只有 §4.7 的 C 对照行，从 §3.3/§3.7/§3.8 按号回查都会落空。 — 在 §3.2.1 开头补一句定义（D-I1 值可跨镜像、D-I2 来源可追溯、D-I3 所有权明确、D-I4 校验先于消费），§4.7 保留 C 对位。 — 依据: outline-ch34:§3.2, code:§Ch2. 四条不变量
- [P3] §3.2 — §3.2.2 开头留着 §3.2.1 的台账收尾语：「已删字段的去向见下表」与「下表列 22 个退场字段的去向」所指的表都在 §3.2.1 上文，「见下文『两种控制台』段」的段也在上文，读者在 §3.2.2 往下找不到任何一项。 — 把这三句移回 §3.2.1 末尾或改成明确的 §3.2.1 引用，§3.2.2 从参数规约规则开始。 — 依据: outline-ch34:§3.2

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch1. 核心抽象
- §3.1 OK — outline-ch34:§3.1, code:§Ch4. 衔接声明
- §3.2 OPEN — 依据: outline-ch34:§3.2, code:§Ch2. 四条不变量
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8
- §4 OK — outline-ch34:§Ch4 大纲（实现）
- §4.1 OK — outline-ch34:§4.1
- §4.2 OK — outline-ch34:§4.2
- §4.3 OK — outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 缺数字: §3.2.3.1 分区表 — 只给容量与元素宽度，各分区的字节上限（如 sources 296 × 72 = 21312 B）要读者自乘，没有一行汇总。

SUBAGENT WORK END
