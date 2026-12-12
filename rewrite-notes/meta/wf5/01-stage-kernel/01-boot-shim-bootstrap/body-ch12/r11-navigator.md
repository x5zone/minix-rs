<!-- wf5 {"body_sha": "90be978227842c4f835a496f5848fdafc5cbf0e698e04bf2e8175fdf9cce97e9", "commit": "d331fd987e256244e7bfac6cbd95b3537c8473e2", "dispatch": "ses_wf501bootbodych111naviga9b0f7094dc42", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r11-f0077a49/artifact/body-ch12-3dd9e7cd.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r11-f0077a49/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r11", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1 — 章首段把「由 `kmain` 覆盖进 `kinfo` 的 `boot_procs` 字段」这句原样重复了两遍，读者在进入本章第一段就读到复制粘贴痕迹，章节入口的引导力被削弱 — 删去后一个重复分句，只保留一处 — 依据: outline-ch12:§构件声明、outline-ch12:§本质 / 大纲原则

## Verdicts
- §1 OPEN — 依据: outline-ch12:§构件声明
- §1.0 OK — 对照 outline-ch12:§1.0、fact:pre
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.2、fact:fact#F2
- §1.3 OK — 对照 outline-ch12:§1.3、fact:fact#F1
- §1.4 OK — 对照 outline-ch12:§1.4、outline-ch12:§Ch1 大纲（理论）
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）、outline-ch12:§构件声明
- §2.0 OK — 对照 outline-ch12:§2.0、fact:fact#F2
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F2
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F5
- §2.3 OK — 对照 outline-ch12:§2.3、fact:fact#F2

## Probes
- 跳读点: §2.2 字段表 —— 表前一句已给出“写入暂存、由 I1 复制”的结论，赶主线时可只读该句与表头，再按需回查具体行。
- 结构判定: §1 按“对象→判据→对照→自检”推进，§2 按“复制→I4→I2→I3→字段→清单”推进，两章各有一个小结收口，节序可顺读也可按 §1.4/§2.3 的表回查。
- 回读: 读到 §2.1 的 I4 时需回看 §1.2 的表；§1.2 已给出 I4 的破坏形态，回读成本低。
- 可删句: §1 首段重复的“由 `kmain` 覆盖进 `kinfo` 的 `boot_procs` 字段”半句（已记 finding）。

SUBAGENT WORK END
