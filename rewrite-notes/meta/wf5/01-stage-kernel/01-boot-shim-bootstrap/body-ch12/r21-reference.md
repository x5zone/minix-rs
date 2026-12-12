<!-- wf5 {"body_sha": "3e58973cd9b9d04b4aeab7fb19e648fee276c2575f604b04b16c561455fef58c", "commit": "02b88482dca1390c2f94ed45eaab8a9ee37a11bc", "dispatch": "ses_wf501bootbodych121refere511977260c31", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r21-4e65d876/artifact/body-ch12-b5516724.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r21-4e65d876/reference.prompt.md": 1.0}, "role": "reference", "round": "r21", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §2.1 — `machine` 与 `BOARD_ID_INTEL` 首次出现只有名字、没有锚点，参考读者无法在章内定位其定义 — 补 `[machine](minix3/minix/kernel/usermapped_data.c:machine)` 与 `[BOARD_ID_INTEL](minix3/minix/include/minix/board.h:BOARD_ID_INTEL)` — 依据: §1.1, §1.2
- [P3] §2.3 — 清单表直接用 I1–I4，节内没有判据或指向 §1.2 的路标，随机跳查要先猜编号含义 — 节首补一句「I1–I4 的判据见 §1.2」 — 依据: §1.2

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, fact:fact#F1
- §1.0 OK — outline-ch12:§1.0, fact:fact#F3
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F2
- §1.4 OK — outline-ch12:§1.4, outline-ch12:§1.3
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F2
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2, fact:fact#F3
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F2

## Probes
- 缺数字: §2.1 的 `sizeof(kinfo.boot_procs) == sizeof(image)` 只说两边相等，没有给出 `NR_BOOT_PROCS` 的条目数与 `boot_image` 的字节规模，查具体规模仍需另翻 `param.h`/`table.c`。
- 回读: §2.0 引用 `.usermapped` 最终全局时回指 §1.2，而 `kinfo`/`kmessages` 的定义锚点在 §1.1；§1.3 末句「发送侧」要回 §1.2 开头读定义。
- 结构判定: §1.4、§2.2、§2.3 三张表分工写明（概念自检/字段映射/代码清单），随机跳查基本能在一跳内闭环；唯一断点是 §2.3 用了 I 编号却没有 §1.2 路标。
- 未读懂处: 无。I1 的两次复制、I4 的 NULL 穿透链与 I2/I3 的代码落点都能按节内锚点逐段核对。
- 可删句: 无。§1.3 末句与段首的路径限定内容相近，但承担向 Ch3 的收束，保留。

SUBAGENT WORK END
