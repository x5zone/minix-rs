<!-- wf5 {"body_sha": "37e48df35b91468f73342e5916c153f54cd4c7aa3f72dd79ae3a5e647b11612b", "commit": "ea85850b333b18acf1a4902f72f2a223c04fec6b", "dispatch": "ses_wf501bootbodych117instru70cca20305f2", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r17-61d62735/artifact/body-ch12-45c1a05e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r17-61d62735/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r17", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §2.2 — 字段表缺大纲要求的综合失败形态：错误字段仍随暂存 kinfo 被 I1 整体复制，接收侧得到结构完整但语义错误的内存视图 — 在字段表前或表后补一句该结论 — 依据: outline-ch12:§2.2
- [P3] §1.1 — boot_image 定义里插入 endpoint 属 12 篇的指路，该字段在本章没有角色，增加悬空概念 — 删去该括注，或移到定义之后的范围说明 — 依据: outline-ch12:§1.1
- [P3] §2.2 — 「发送侧指 Ch3 设计章里…」重复 §1.2 已给出的定义，读者为同一概念付两次钱 — 改为「发送侧的命名与分类见 Ch3 §3.6」 — 依据: outline-ch12:§2.2

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、fact:fact#F1
- §1.0 OK — 对照 outline-ch12:§1.0、fact:fact#F1
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.2、fact:fact#F2
- §1.3 OK — 对照 outline-ch12:§1.3、fact:fact#F3
- §1.4 OK — 对照 outline-ch12:§1.4、outline-ch12:§构件声明
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）、fact:fact#F1
- §2.0 OK — 对照 outline-ch12:§2.0、fact:fact#F1
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F2
- §2.2 OPEN — 依据: outline-ch12:§2.2
- §2.3 OK — 对照 outline-ch12:§2.3、fact:fact#F1

## Probes
- 未落地前置: §1.2 末段「进入高半」只指向 02 篇，本章没有一句定义；读者需先接受这个前置术语才能理解该边界。
- 结构判定: 节序与 outline-ch12 的 §1.0→§1.4、§2.0→§2.3 一致，两处小结与两处章末掌握物齐备。
- 依赖图: §1.1 三对象 → §1.2 I1–I4 → §1.3 三路径 → §2.0/§2.1 代码落点 → §2.2 字段 → §2.3 清单；没有反向依赖。
- 三架构: §1.3 的「实现各异」与「语义同一」两句都在，且小结复述；没有只并列三种机制。
- 构件: 大纲声明不需要的失败对照未以别名出现；问题入口、前置基础、最小复算、术语表也都没有出现；两处小结为声明所需。
- 工作记忆: §1.2 的 I4 破坏形态与 §2.2 的十字段表是密度峰值，均有驱动问题与结论句托底。
- 回读: §2.2 的字段表需要回看 §2.0 的第二次 memcpy 与 §2.1 的 I4 符号链，表内已回指。

SUBAGENT WORK END
