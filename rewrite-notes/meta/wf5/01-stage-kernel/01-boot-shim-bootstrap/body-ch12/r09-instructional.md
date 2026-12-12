<!-- wf5 {"body_sha": "514031b7bb2840735b87ad0b214d9c951c4f40eecf2ecb2dac0b32b51724db67", "commit": "0b8f20ba559f6bd319b32fc0e05d3c1e8b71870c", "dispatch": "ses_wf501bootbodych109instrud41ba016872b", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r09-491fbf9c/artifact/body-ch12-1f9a7801.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r09-491fbf9c/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r09", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.1 — `image[]` 段没有回答“在哪个窗口内可用”，§1.1 末句却称三个对象的窗口差异已逐项说明，§1.4 该行又回指 §1.1，读者按回指找不到窗口答案 — 在 `image[]` 段补“`image[]` 随内核镜像常驻，不存在暂存/最终窗口” — 依据: outline-ch12:§1.1, §1
- [P3] §1.3 — “命名约定见 §2.2”与本节末句“见 Ch3 §3.6”及 §2.2 的“分类与命名见 §3.6”指向不一致，读者会被转两次 — 改为“命名与分类见 Ch3 §3.6” — 依据: outline-ch12:§1.3, §2.2

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则、outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0
- §1.1 OPEN — 依据: outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.2、fact:fact#F2
- §1.3 OK — outline-ch12:§1.3
- §1.4 RESOLVED — F-b5b9ecc0803f — "`image[]` 随内核镜像常驻，不存在暂存/最终窗口"
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）、fact:fact#F1
- §2.0 OK — outline-ch12:§2.0
- §2.1 OK — outline-ch12:§2.1、fact:fact#F2
- §2.2 RESOLVED — F-bc64aeeca81c — "未列字段按篇章归属处理"
- §2.3 OK — outline-ch12:§2.3

## Probes
- 未落地前置: §1.1 的 `kmessages` 段只把“后续输出”当消费者，内核消息输出路径（谁读 `.usermapped` 的 `kmess`）在本章没有落点；读者只能记住一个抽象的“输出”。
- 概念依赖: 三问 → 三对象 → I1–I4 → 三路径 → §1.4 自检 → §2.0–§2.1 代码 → §2.2 字段 → §2.3 清单；主链每个新符号首次出现都有同段解释或回指。
- 节序建议: 维持 §1.0→§1.1→§1.2→§1.3→§1.4→§2.0→§2.1→§2.2→§2.3；§2.1 的 I4→I2→I3 与 `kmain` 代码同序，不建议改。
- 负荷判定: Ch1 §1.1–§1.2 符号密度偏高（`kinfo_t`/`kmessages`/`image[]`/`boot_procs`/`param_buf`/`.usermapped`），但按三对象分块并由 §1.4 回收，未到读不下去。
- 回读: §1.4 的 `image[]` 行回指 §1.1，而 §1.1 的 `image[]` 段没有窗口答案，读者需要回读两次（见 Findings 的 P2）。
- 结构判定: 页首 H1 下先 `## 1. 概述` 再 `### 1.0`，章首段在第一个 `###` 前；两章小结均在；失败对照声明“无”，正文无独立失败对照块；三架构段有“实现各异/语义同一”。
- 可删句: §1.0 首段末句“这是 boot 进程镜像表而非调度用的进程表（§1.1）”是预览，§1.1 会展开；保留作路标，不算冗余。
- 三架构: §1.3 用“实现各异”段对比 Multiboot 与 bootargs，用“语义同一”段收束到同一 `kinfo_t` 与 I1–I4；§1.4 与 Ch1 小结再次回扣。

SUBAGENT WORK END
