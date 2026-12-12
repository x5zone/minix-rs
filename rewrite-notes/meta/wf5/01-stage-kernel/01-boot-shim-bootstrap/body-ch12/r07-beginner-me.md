<!-- wf5 {"body_sha": "93182aaa218edeede27f166853c88536c52112a5e0a972476162ccb3795b4e04", "commit": "c23984941c9bc3790f0a5bc20aa3f94b215258dd", "dispatch": "ses_wf501bootbodych107beginnf7f67db75833", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r07-0b8d829a/artifact/body-ch12-23d41c7a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r07-0b8d829a/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r07", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.0 — “进程表字段则由内核自带的进程镜像表 `image[]` 覆盖”仍是“进程表”与“进程镜像表”混名，与同章“调度用的进程表/`proc_init` 是进程表初始化”的区分相反，读者会误以为调度进程表由 `image[]` 填 — 最小修法：改为“boot 进程镜像表字段 `kinfo.boot_procs` 则由内核自带的 `image[]` 覆盖” — 依据: outline-ch12:§1.1、fact:fact#F1
- [P2] §1.4 — 自检表“缺项”行的答案栏仍是提纲占位 `<缺失的接收对象/不变量/路径行名；无则写“无”>`，读者看到的是没填完的模板，答案键失去作用 — 最小修法：按大纲填“缺项：无”（或列出实际缺项） — 依据: outline-ch12:§1.4
- [P3] §1.1 — 三个概念问句提出后没有就地答案或指路：第一句“只区分暂存与最终”是边界说明不是答案，第二句以问号收段，第三句只靠“内核自带”隐含作答 — 最小修法：在各问句后补“（答案见 §1.2 的 I1）”，并删去第一句的空转答句 — 依据: outline-ch12:§1.1、outline-ch12:§1.2

## Verdicts
- §1 OK — 依据: outline-ch12:§本质 / 大纲原则、outline-ch12:§Ch1 大纲（理论）、fact:fact#F1
- §1.0 OPEN — 依据: outline-ch12:§1.0、outline-ch12:§1.1
- §1.1 RESOLVED — F-6b73af55b684 — "`kmain` 不重新构造进程镜像表 `image[]`，而是用 `image[]` 整段覆盖全局 `kinfo.boot_procs`"
- §1.2 OK — 依据: outline-ch12:§1.2、fact:fact#F2
- §1.3 OK — 依据: outline-ch12:§1.3、fact:fact#F1、fact:fact#F3
- §1.4 OPEN — 依据: outline-ch12:§1.4
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 实现）、fact:fact#F1
- §2.0 OK — 依据: outline-ch12:§2.0、fact:fact#F1
- §2.1 OK — 依据: outline-ch12:§2.1、fact:fact#F1、fact:fact#F2
- §2.2 OK — 依据: outline-ch12:§2.2、fact:fact#F5
- §2.3 OK — 依据: outline-ch12:§2.3、fact:fact#F2

## Probes
- 未读懂处: §1.1 三个“为什么”问句没有就地答案或指路，第二句问完即收段，需自行到 §1.2 的 I1 找答案
- 可删句: 未发现纯重复段；§1.2 与 §2.0 各讲一次同一复制关系，一处给概念、一处给代码，保留
- 回读: §2.2 节选里 `kinfo.` 与 `cbi->` 混用，回读 §1.1 的“`pre_init` 以 `&kinfo` 传入”才把两名接上
- 结构判定: Ch1 理论章与 Ch2 代码章成立；§1.4 概念表与 §2.3 代码清单分工清楚，未发现构件越位

SUBAGENT WORK END
