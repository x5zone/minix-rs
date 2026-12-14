<!-- wf5 {"body_sha": "92444d774d725a3cbd868cf4bb3a497bba3c614477c5b499a4930f02b4acc0ee", "commit": "0d1a237fc0cf051cc67a720e1d8d802c9941f36a", "dispatch": "ses_wf501bootbodych308naviga2d74944c3bb2", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r08-14915c16/artifact/body-ch34-756420ef.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r08-14915c16/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r08", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P1] §3.2 — D-I1–D-I4 被全章反复引用却从未定义：§3 导语写「定义见 §3.2.1」，而 §3.2.1 实为字段台账，章题「四条不变量」因而悬空。 — 在 §3.2 的类型分工处补四行定义：值可跨镜像（指针/句柄不可）、来源可追溯、所有权明确、校验先于消费（措辞照设计 Ch2）。 — 依据: outline-ch34:§3.2, code:§Ch2. 四条不变量
- [P3] §3.2 — 节内四处指路仍按字段表在 §3.2.2 的旧结构写：§3.2.1 的「其余 C 字段…见 §3.2.2」、§3.2.2 的「已删字段的去向见下表」「见下文「两种控制台」段」「下表列 22 个退场字段」，但字段去向表与控制台段实际都在 §3.2.1，§3.2.2 下表是十条参数分歧。 — 四处改指 §3.2.1 的对应表/段，或删去重复句。

## Verdicts
- §3 OK — 对照: outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 对照: outline-ch34:§3.1、fact:fact#F4
- §3.2 OPEN — 依据: outline-ch34:§3.2、code:§Ch2. 四条不变量
- §3.3 OK — 对照: outline-ch34:§3.3、fact:fact#F5
- §3.4 OK — 对照: outline-ch34:§3.4、fact:fact#F5
- §3.5 OK — 对照: outline-ch34:§3.5
- §3.6 OK — 对照: outline-ch34:§3.6、fact:fact#F3
- §3.7 OK — 对照: outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照: outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照: outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照: outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.2 OK — 对照: outline-ch34:§4.2、fact:fact#F4
- §4.3 OK — 对照: outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — 对照: outline-ch34:§4.4
- §4.5 OK — 对照: outline-ch34:§4.5
- §4.6 OK — 对照: outline-ch34:§4.6
- §4.7 OK — 对照: outline-ch34:§4.7、fact:fact#F1、fact:fact#F2
- §4.8 OK — 对照: outline-ch34:§4.8
- §4.9 OK — 对照: outline-ch34:§4.9

## Probes
- 跳读点: §3.2.3.1 wire 字节布局表——只核对运行期四字段的读者可跳过完整偏移表，直接看 §4.6 的信封字段表。
- 回读: §3.2 开头五行主线是 3.2.1–3.2.4 的索引，读细节前回读一次最省。
- 结构判定: Ch3 从类型到反例、Ch4 按导语给出的十段阅读顺序推进，两章都可按节跳读。

SUBAGENT WORK END
