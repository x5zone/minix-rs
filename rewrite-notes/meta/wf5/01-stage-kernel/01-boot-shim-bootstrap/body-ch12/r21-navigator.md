<!-- wf5 {"body_sha": "ed6310cc1af186ab0d9a76bcae55aef5014ced561c4317db19ed3a670ed8340a", "commit": "02b88482dca1390c2f94ed45eaab8a9ee37a11bc", "dispatch": "ses_wf501bootbodych121naviga4c7f90d5f866", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r21-4e65d876/artifact/body-ch12-b5516724.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r21-4e65d876/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r21", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.2 — 正文 I3 句首现 `BKL_LOCK`/`proc_init` 而未给释义，两个符号的解释要到 §2.1 才出现，Ch1 读者在这里缺一个落点 — 把该句的 `BKL_LOCK`/`proc_init` 换成「下游进程初始化」，或补一句括注「（大内核锁入口与进程表初始化，§2.1 展开）」 — 依据: outline-ch12:§1.2

## Verdicts
- §1 OK — outline-ch12:§构件声明, outline-ch12:§Ch1 大纲（理论）, fact:fact#F1
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§本质 / 大纲原则
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F2
- §1.4 OK — outline-ch12:§1.4, outline-ch12:§构件声明
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, outline-ch12:§构件声明, fact:fact#F2
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, outline-ch12:§Ch2 大纲（C 实现）

## Probes
- 跳读点: §1.2 的四条不变量表与 §2.0 的两次 memcpy 代码段——先读这两处即可拼出「对象→判据→代码」的全章骨架，其余小节按需回读
- 未读懂处: §1.2 首现的 BKL_LOCK/proc_init 没有释义（见 Findings 同位置记录）；其余术语在首现处有释义或有明确去向（如 §1.3 的「辅助面」指向 Ch3 §3.6）
- 可删句: 无（§1.2 末段与 §1.4 自检表互补，不构成重复）
- 回读: §1.2 的 I1–I4 在 §1.4、§2.1、§2.3 反复复用，回读一次定义即可；§2.2 字段表可跳过，不影响 §2.3
- 结构判定: 两章都是「概念→判据→代码→自检」的线性结构，节序可跳读；§2.2 是局部夹具，不是独立主线
- 章末结论: Ch1 小结给出总纲并指向下一章；Ch2 小结回扣四条判据的代码形态与三个窗口，收束清楚

SUBAGENT WORK END
