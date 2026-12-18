<!-- wf5 {"body_sha": "9e82c1bdc73343160cf8096ab57de39b9fb0f597e09b3e08e8f0d6248618c228", "commit": "8714a91a226658cabd9f309e4d017cc77c22b14a", "dispatch": "ses_wf502highebodych114instru174646ce2071", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r14-35603e1c/artifact/body-ch12-f6cc4e10.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r14-35603e1c/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r14", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.7 — F-2c5c4353aac2 仍成立：§2.3 已逐条讲过 ARM32 入口寄存器与 `ldr sp`/`bx r2` 序列，§2.7 只是复述，修复提交仅改了标点（「（先设栈再跳转）」→「：先设栈、再跳转。」），没有新增对照信息。 — 最小修法：把 §2.7 压成两架构对照表（入口寄存器、设栈、跳转、共同语义各一行）或并进 §2.6 的 ARM 行（同时消掉 §2.7→§2.6 的节号倒序），细节指回 §2.3，并同步 §2.0 路线。 — 依据: §2.3, outline-ch12:§2.7
- [P3] §1.2 — J2 同一行里「镜像跨距」与「检查镜像跨度」并用，同一个量两个名字。 — 最小修法：统一为「跨距」，§2.4/§2.5 同步。 — 依据: §1.2, §2.4
- [P3] §2.5 — 「切根/页根」与 §1.2 的「装根」、§2.4 的「页目录（CR3）」指同一结构，术语换了名字。 — 最小修法：统一为「切换页目录（重写 CR3）」，首次出现处定义一次。 — 依据: §1.2, §2.4

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 对照 outline-ch12:§1.0
- §1.1 OK — 对照 outline-ch12:§1.1
- §1.2 OK — 对照 outline-ch12:§1.0（J1–J4 定义）
- §1.3 OK — 对照 outline-ch12:§1.0（范围边界）
- §1.4 OK — 对照 outline-ch12:§1.2（小结）
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.2A OK — 对照 outline-ch12:§2.1、outline-ch12:§2.2、fact:fact#F1
- §2.3 OK — 对照 outline-ch12:§2.3、outline-ch12:§2.4、fact:fact#F2、fact:fact#F3
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.7 OPEN — F-2c5c4353aac2
- §2.6 RESOLVED — F-39dd1ca568ff — "以上 C 源事实交给 Ch3 设计对照。"

## Probes
- 未落地前置: §2.3「只跳不切」推演 — 它把「pg_identity 铺满 4 GiB」当前提用，而 pg_identity 的代码与解释到 §2.4 才落地，§2.3 只有一句「映射与栈落点见 §2.4/§2.5」的指路。
- 依赖图: §1.1 四时刻 → §1.2 J1–J4 → §2.1 VMA/LMA 与 AT() → §2.2 p_paddr/LOADADDR 对账 → §2.2A unpaged 两套命名 → §2.3 入口寻址（依赖 §2.1/§2.2A）→ §2.4 建表五步（依赖 §2.2A 的静态量）→ §2.5 栈落点（依赖 §2.2A 的 mpx.o 结论）→ §2.7/§2.6 收束。
- 构件声明: 小结两处都在（§1.4/§2.6）；没有「失败对照」标题，各节只保留局部失败形态，与大纲「无（失败对照归 Ch3）」相容。
- 结构判定: 入口（§2.3）先于映射（§2.4）的倒置有明确理由（先交代控制流起点），其余依赖顺序成立；§2.7 与 §2.6 的倒序随 §2.7 的合并一并处理。

SUBAGENT WORK END
