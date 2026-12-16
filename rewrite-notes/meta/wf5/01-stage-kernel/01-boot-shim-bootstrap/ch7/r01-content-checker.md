<!-- wf5 {"body_sha": "1532132424a7e83b9cdd837bca17291ae71ddb9e0b003b3bb998b73c31930750", "commit": "bf7f3e15ca4db043e2b6ae0158bd2cc24bcd946e", "dispatch": "ses_wf501bootch701contenfe0aa3eda00a", "reads": {"prompt/briefs/content-checker.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/ch7/r01-0cfc6d4c/artifact/ch7-be22bcb1.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/ch7/r01-0cfc6d4c/content-checker.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/ch7/r01-0cfc6d4c/inputs/body-ch34-df717afb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/ch7/r01-0cfc6d4c/inputs/body-ch5-19a2b48a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/ch7/r01-0cfc6d4c/inputs/body-ch6-015281d9.md": 1.0}, "role": "content-checker", "round": "r01", "rules": "cfea16e1578182cf", "unit": "ch7", "upstream": {"body-ch34": "df717afb4555b481084b0381f4fe7978542386ace941cee404098023e1d28d2d", "body-ch5": "19a2b48acdc298682433d12a0b3e863a42f7675393fcf33852fb46cc2815f6a0", "body-ch6": "015281d952974c1a1b7bf50f40aab3733c9b3be326c474d3aa25a46440a5985b"}} -->
## Findings
- [P1] §7.5 — 速查表的「相关章节」列与现行正文脱节：10 行引 §2.4/§2.5.2/§2.5.3/§2.6（Ch2 现只有 §2.0–§2.3），另有 §3.2.2、§3.4.3、§3.7/§4.5 等错指，`overlaps` 行的 A–D 函数名与 `load_stack` 也不在正文出现。 — 按现行节号逐行重对「相关章节」；正文没点名的符号先补点名，或改用正文已有的「防线 A–D」表述。 — 依据: §7.5, body-ch34:§4.7, body-ch34:§3.2
- [P2] §7 — 「四条不变量及其问法」只指 §1.2（接收侧 I1–I4），漏掉同号不同义的设计侧 D-I1–D-I4（定义在 §3.2.1、证据矩阵在 §5.1），且 I1 的设计侧反例在 §3.8 不在 §1.2。 — 补 §3.2.1 与 §5.1，并改正反例指路。 — 依据: §7, body-ch34:§3.2, body-ch5:§5.1
- [P3] §7 — 「C 真值」列了 `main.c:cstart`，却没有 §4.7 明确指出的本篇 C 接收点 `main.c:kmain`。 — 补上 `main.c:kmain`（cstart 是否保留由作者定）。 — 依据: §7, body-ch34:§4.7
- [P2] §7.1 — 后续篇清单把评审对话草稿 `smp_gpt_v3.md` 与正式篇并列（该文件开头就是「这版我觉得…」，不是成篇文档），同段还有「待…成篇后在此回指」的临时承诺。 — 删掉草稿条目与承诺句，SMP 待办留在 TODO-workflow。 — 依据: §7.1
- [P3] §7.2 — 清单自述「只列主干文件、小文件在括注里不重复列出」，但 §1.1/§2.1/§2.2 还引用了 `board.h`、`type.h`、`proc.c`、`spinlock.h`、`usermapped_data.c` 五个 C 文件，既不在主清单也不在括注。 — 补进主清单或括注。 — 依据: §7.2

## Verdicts
- §7 OPEN — 依据: §7, body-ch34:§3.2, body-ch5:§5.1
- §7.1 OPEN — 依据: §7.1
- §7.2 OK — 依据: §7.2
- §7.3 OK — 依据: §7.3, body-ch34:§3.5
- §7.4 OK — 依据: §7.4, body-ch5:§5.4, body-ch6:§6.4
- §7.5 OPEN — 依据: §7.5, body-ch34:§4.7

## Probes
- 结构判定: 六个位置齐全；§7.5 的三列表格结构完整，问题集中在「相关章节」列。
- 回读: §7 顶部「四条不变量」一段要同时回读 §1.2 与 §3.2.1 才分得清两套同号不变量。
- 跨篇核对: §7.1 的 02 §3.6/§4.5 与 §7.5 的 02 §5.2 实读确认存在；03/04/05 篇的括注主题也能在各自文档检索到。
- 未读懂处: 「三张 C→Rust 表」在正文只找到 §4.7 与 §7.5 两张明确成表，第三张没有指认。

SUBAGENT WORK END
