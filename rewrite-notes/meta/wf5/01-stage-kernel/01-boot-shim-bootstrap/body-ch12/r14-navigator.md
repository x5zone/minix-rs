<!-- wf5 {"body_sha": "1debdc87df701793ac6789d4d6299feb6268ff259757037ae991f1d681e7848e", "commit": "ea05681897273aaaf02945dffcde1f8bd26d1d8e", "dispatch": "ses_wf501bootbodych114navigad2405c534379", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r14-58cd025c/artifact/body-ch12-8111fe3b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r14-58cd025c/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r14", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.3 — 末句「本节只做 C 侧对照」与本节的 riscv64 示意路径不一致 — 改为「本节只做 C 侧事实对照；riscv64 行仅为契约示意」 — 依据: outline-ch12:§1.3

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、outline-ch12:§1.0
- §1.0 OK — 对照 outline-ch12:§1.0
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.2、fact:fact#F2
- §1.3 OK — 对照 outline-ch12:§1.3、fact:fact#F1
- §1.4 OK — 对照 outline-ch12:§1.4
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）、outline-ch12:§2.0
- §2.0 OK — 对照 outline-ch12:§2.0、fact:fact#F1
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F2
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F5
- §2.3 OK — 对照 outline-ch12:§2.3

## Probes
- 跳读点: §1.4 — 十一行自检表可等读完 §1.2/§1.3 后再按「答案要点」回填；第一遍只需记住三对象、四不变量、三条路径的骨架。
- 结构判定: 标题与 §1 首段给出总问题，§1.0 三问、§1.1–§1.3 逐层展开，§1.4/§2.3 两张自检表回收，两个小结把 Ch1/Ch2 的结论收住，节序可跳读。
- 未读懂处: 无；I1–I4 与三问的回收点在 §1.4 标明，§2.1 的 I4→I2→I3 展开序在节首解释。
- 回读: §2.1 的 BKL_LOCK 链接指向 smp.c 的使用点，§2.3 指向 spinlock.h 的定义点；两处都可到达，不影响跳读。

SUBAGENT WORK END
