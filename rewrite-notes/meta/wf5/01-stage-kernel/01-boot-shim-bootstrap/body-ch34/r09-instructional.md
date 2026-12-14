<!-- wf5 {"body_sha": "2f1d46dc8e5af0ef71bfb99a37e29b2b14346645f9d4ea413ec73c2211060d39", "commit": "62e2495f1c97d92ba65b06bdeb7b149abd2c12a4", "dispatch": "ses_wf501bootbodych309instru1d5b92b11b7d", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r09-3054e148/artifact/body-ch34-0f823595.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r09-3054e148/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r09", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §3.3 — 「来源门」全篇只出现一次且未定义，同句还用英文「provenance」，后文同一概念写作「来源审计」/「strict 门」。最小修法：统一为「来源审计」，并把「provenance」写成「来源身份」。

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 对照 outline-ch34:§3.1、code:§Ch1. 核心抽象、fact:pre
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch2. 四条不变量、fact:fact#F5
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 对照 outline-ch34:§3.5
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch4. 衔接声明
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1
- §4.2 OK — 对照 outline-ch34:§4.2
- §4.3 OK — 对照 outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A、code:§Ch4. 衔接声明
- §4.4 OK — 对照 outline-ch34:§4.4
- §4.5 OK — 对照 outline-ch34:§4.5
- §4.6 OK — 对照 outline-ch34:§4.6
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1、fact:fact#F2
- §4.8 OK — 对照 outline-ch34:§4.8
- §4.9 OK — 对照 outline-ch34:§4.9
- §3.2 RESOLVED — F-8c96d235e515 — "退场或换载体，逐个去向见本节 22 字段表"
- §3.2 RESOLVED — F-f9db15fe1898 — "四条设计侧不变量先在这里定名：D-I1 值可跨镜像"

## Probes
- 依赖图: D-I1→§3.2.3/§3.2.4，D-I2→§3.3，D-I3→§3.4/§3.7，D-I4→§3.7；BootReport→KernelInfo 在 §3.2 与 §4.4 收口
- 节序建议: 维持现序；Ch4 先路径细节后接收构造，与 §4.1 的阅读顺序声明一致
- 未落地前置: 无（本章引用的前置概念都在 §3.2.1 或 §4.1 之前给出定义）
- 结构判定: 通过（Ch3 章首段、不变量定名、失败对照与小结齐全；Ch4 章首段、落地区清单与小结齐全）
- 工作记忆: 稳定编号三套（Step 0–4、UEFI 动作 1–9、防线 A–D）由 §4.1 交代用途，节内局部编号另说
- 回读: §3.2.3.1 的偏移表与 §4.6 的 bump 字段表需要对读，两处互相回指

SUBAGENT WORK END
