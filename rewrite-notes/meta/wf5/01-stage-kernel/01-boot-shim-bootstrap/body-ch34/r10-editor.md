<!-- wf5 {"body_sha": "bb8e66a03ca1eb6080ae31f20863765a6da0ce7e65f4b46d5b4fcb25fc6301ea", "commit": "86d670fa57fee81774e3cf79b60b8a6b70ef4f20", "dispatch": "ses_wf501bootbodych310editor7865d27cc69c", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r10-4e9b2afa/artifact/body-ch34-f92a44eb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r10-4e9b2afa/editor.prompt.md": 1.0}, "role": "editor", "round": "r10", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §3.2 — §3.2.1 的退场字段台账自称「19 行、22 个字段」，但表实为 20 行；按合并行计字段是 23 个（26 个 C 字段减去保留的 module_list/memmap/param_buf），且「22」在表前、表后共出现三处 — 把三处「22 个字段」改为「23 个字段」、「19 行」改为「20 行」，或删去自报计数只留表 — 依据: fact:fact#F1

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F4
- §3.2 OPEN — 依据: fact:fact#F1
- §3.3 OK — 对照 outline-ch34:§3.3、fact:fact#F5
- §3.4 OK — 对照 outline-ch34:§3.4、fact:fact#F5
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch4. 衔接声明
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1、outline-ch34:§Ch4 大纲（实现）
- §4.2 OK — 对照 outline-ch34:§4.2、fact:pre
- §4.3 OK — 对照 outline-ch34:§4.3、fact:pre
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OK — 对照 outline-ch34:§4.5、code:§Ch2. 四条不变量
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch3. 决策清单
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1
- §4.8 OK — 对照 outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 可删句: §3.2.1 表后的「上表列 22 个退场字段的去向，不是现役字段数；读表时只按现役 10 个语义字段核对。」与表前说明重复，可并入前句。
- 结构判定: Ch3 有失败对照与本章小结；Ch4 无失败对照标题、小结收在 §4.9，符合构件声明。
- 回读: §3.2.3 的版本号段一句内叠了协议身份、信封版本与 source 的两种限定用法，第二遍才分清。
- 术语: 未发现词表外的新直译或生造词；取件、落地区、换手均沿用上游既定术语。

SUBAGENT WORK END
