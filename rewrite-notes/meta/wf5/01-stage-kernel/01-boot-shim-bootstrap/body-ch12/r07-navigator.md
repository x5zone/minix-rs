<!-- wf5 {"body_sha": "8102a406321c741a2dad6bd1f3c6ec1dfeda56e45b66aebabad85ce08f0200a4", "commit": "c23984941c9bc3790f0a5bc20aa3f94b215258dd", "dispatch": "ses_wf501bootbodych107naviga8f7c6cf8b472", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r07-0b8d829a/artifact/body-ch12-23d41c7a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r07-0b8d829a/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r07", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
（无）
跳读点: §1.2 的四条不变量表可单独跳读；每行已给判据与破坏形态，表后四段只是展开，代码落点在 §2.1。

## Verdicts
- §1 OK — 依据: outline-ch12:§本质 / 大纲原则、§1. 概述：章首段点明三对象/四不变量/多路径收敛的主线，标题与首段足以建立本章地图。
- §1.0 OK — 依据: outline-ch12:§1.0、fact:fact#F1：三问开场，范围边界（cstart 归 03、链接布局归 02）与大纲一致。
- §1.1 OK — 依据: outline-ch12:§1.1、fact:fact#F1：三对象逐一交代产生者/消费者/窗口，image[] 明确为 kernel 自带表而非 loader 载荷。
- §1.2 OK — 依据: outline-ch12:§1.2、fact:fact#F2：I1–I4 的名称、判据、破坏形态齐备，编号契约可循。
- §1.3 OK — 依据: outline-ch12:§1.3：两条已证实 C 路径与 riscv64 示意分列，并点明「实现各异、语义同一」。
- §1.4 RESOLVED — F-ce5bfc8741c1 — "缺项：<缺失的接收对象/不变量/路径行名；无则写“无”>"
- §2 OK — 依据: §2. C 源码分析、fact:fact#F1：章首段从 Ch1 判据落到 kmain 接收段，以「为什么复制」引入。
- §2.0 OK — 依据: outline-ch12:§2.0：两次 memcpy 的源/目标/长度表与失败层次齐备，回扣 I1。
- §2.1 OK — 依据: outline-ch12:§2.1、fact:fact#F2：I4→I2→I3 按 kmain 代码序展开，并明说与 §1.2 定义序不同。
- §2.2 OK — 依据: outline-ch12:§2.2、fact:fact#F5：字段表注明非全集，逐行回指 I1/I2/I4，I3 不列表。
- §2.3 OK — 依据: outline-ch12:§2.3：五步清单行序与 §2.1 一致，并与 §1.4 自检表的分工说明。

## Probes
- 结构判定: Ch1 五节（1.0–1.4）、Ch2 四节（2.0–2.3）；标题按「问题→对象→判据→对照→掌握物」排列，顺序读与按表跳读都成立。
- 回读: §1.3 的架构对照表信息最密，读 §1.4 自检表前回看「实现各异、语义同一」即可接上。

SUBAGENT WORK END
