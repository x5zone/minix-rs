<!-- wf5 {"body_sha": "37fd732f991ca867ff6e39c52407bb6675263c4f53b0f4ebb39a60c1a4b37aa2", "commit": "7c0839c8ae2003103e00a90a78deb918b36dd6df", "dispatch": "ses_wf501bootbodych116referefa0fb7715b8e", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r16-e7540e47/artifact/body-ch12-51651918.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r16-e7540e47/reference.prompt.md": 1.0}, "role": "reference", "round": "r16", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.1 — 句子「…把它复制到 `.usermapped` 全局 kinfo 后。」在「后」处断句、没有主句，读者要回读上一句才能补出谓语 — 删句末「后」，或补成「之后才被使用」 — 依据: §1.1
- [P3] §1.2 — 「构造侧`pre_init`在交接前写入」中汉字与行内代码之间缺两个空格，与全章「构造侧 `pre_init`」的排版不一致 — 在「侧」后和代码后各补一个空格 — 依据: §1.2
- [P3] §1.2 — 「在第 3 章指」与全章「Ch3 §3.6」的称法不一致，按 Ch3 检索会漏掉这一处 — 改为「Ch3」 — 依据: §1.2
- [P3] §1.4 — 表内「构造侧`pre_init` 在交接前写入」缺「侧」后的空格 — 补一个空格 — 依据: §1.4
- [P3] §2.1 — 「构造侧`pre_init` 在交接前写入」缺「侧」后的空格 — 补一个空格 — 依据: §2.1

## Verdicts
- §1 OK — §1, outline-ch12:§1.0
- §1.0 OK — outline-ch12:§1.0, §1.0
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F3
- §1.4 OK — outline-ch12:§1.4, §1.2
- §2 OK — §2, outline-ch12:§2.0
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, §2.0, §2.1

## Probes
- 缺数字: §2.2 / minix3/minix/include/minix/param.h:param_buf — 只给写入与读取链，未给 MULTIBOOT_PARAM_BUF_SIZE 容量，估算键值串能放多少要另跳 param.h。
- 回读: §2.2 与 §2.3 的判据列只用 I1–I4 编号，跳读时要回 §1.2 取判据原文；两节表内各有一句简述，回读约一屏。
- 结构判定: 11 个小节都能用表或清单直接回答；§1.3 对照表可独立支撑「两条真实路径 + 一条示意」。

SUBAGENT WORK END
