<!-- wf5 {"body_sha": "1b9788a3bcb74c495fdb92db2baa6dad6cb473261bb72f378a88c21c0fe2a5e9", "commit": "ea05681897273aaaf02945dffcde1f8bd26d1d8e", "dispatch": "ses_wf501bootbodych114instru43f7175e839e", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r14-58cd025c/artifact/body-ch12-8111fe3b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r14-58cd025c/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r14", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.4 — `kmessages` 自检行未回答「窗口」，还用「第二次复制」提前引用 §2.0 — 补「与暂存 `kinfo` 同窗口」，并改为「`kmain` 入口复制到 `.usermapped`」 — 依据: outline-ch12:§1.1, outline-ch12:§1.4
- [P3] §1.3 — 末尾「本节只做 C 侧对照」与本节含 riscv64 示意路径相矛盾 — 改为「本节只对照 C 侧两条真实路径，riscv64 仅作示意」 — 依据: outline-ch12:§1.3

## Verdicts
- §1 OK — 对照 outline-ch12:§本质 / 大纲原则、fact:fact#F1
- §1.0 OK — 对照 outline-ch12:§1.0、fact:fact#F1
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.2、fact:fact#F2
- §1.3 OK — 对照 outline-ch12:§1.3、fact:fact#F3
- §1.4 OPEN — 依据: outline-ch12:§1.1, outline-ch12:§1.4
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）、fact:fact#F1
- §2.0 OK — 对照 outline-ch12:§2.0、fact:fact#F1
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F2
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F5
- §2.3 OK — 对照 outline-ch12:§2.3、fact:fact#F2

## Probes
- 未落地前置: §1.2 的「进入高半」与 §1.3 的 Multiboot/bootargs 协议细节在本章只指路、未展开，读者需先把它们当作外部前置接受。
- 结构判定: 三问→三对象→四不变量→三架构→自检，再落到 §2.0–§2.3 的复制、板号、形状与顺序，依赖顺序成立；掌握物中 §1.4 的 `kmessages` 窗口是内容缺项（§1.3 另有表述冲突，见 findings）。
- 回读: §1.4 的「第二次复制」需要回读 §2.0 的编号，已在 §1.4 finding 记录。
- 术语: 「发送侧」在 §1.3 首次出现、§2.2 才定义，当前上下文可推断，未判 finding。

SUBAGENT WORK END
