<!-- wf5 {"body_sha": "f3610f95f7426f3cf22cdc0c3061633e6a5eaf671f44d62b672ccef95a14f320", "commit": "e591782b97a5a0be748c17b73426175a43a0bfe9", "dispatch": "ses_wf501bootbodych307refere2ce958f56d42", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r07-96c4ff36/artifact/body-ch34-dd11c06d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r07-96c4ff36/reference.prompt.md": 1.0}, "role": "reference", "round": "r07", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §3.2 — §3.2.3.1 列了 size（偏移 8，4 B）却未定义，ENVELOPE_CAP 256 B 与 128 B 信封的差额也未说明，参考读者查不到。最小修法：补 size 定义与“256 B 为信封上限、分区从 256 B 起”。

## Verdicts
- §3 OK — outline-ch34:§本质 / 大纲原则, code:§Ch1. 核心抽象, fact:fact#F1
- §3.1 OK — outline-ch34:§3.1, code:§Ch4. 衔接声明, fact:fact#F4
- §3.2 RESOLVED — F-a70d10dccf03 — "两侧实现：C 的 [mb_set_param](minix3/minix/kernel/arch/i386/pre_init.c)"
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch3. 决策清单
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 OK — outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — outline-ch34:§4.5, code:§Ch1. 核心抽象
- §4.6 OK — outline-ch34:§4.6, code:§Ch3. 决策清单
- §4.7 OK — outline-ch34:§4.7, fact:fact#F2
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 缺数字: §4.5 的 SOURCE_RECORD_STORE 只给 296 条 × 72 B，未给合计 21312 B（= §3.2.3.1 的 WIRE_SOURCES_END 29184 − sources 起点 7872）。
- 回读: §3.2 的维度一/维度二要回读 §3.6 与 §4.4 才能落地；两处都有明确指路，不判问题。
- 结构判定: §4 章首的阅读顺序与 4.1–4.9 的实际节序一致；§3.1.1 集中收纳接线状态，其余节只回指，速查可达。

SUBAGENT WORK END
