<!-- wf5 {"body_sha": "6aa1801257106c8b0181411f68ccab364cc51a0bbdc15d3b4a5c414b0611589f", "commit": "44fdcad6b2450b7d5c763da6afa6b7cc944fb15c", "dispatch": "ses_wf502higheseam02naviga04d4ce407fa7", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/artifact/seam-36a38f5c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/inputs/body-ch12-6b123ce0.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/inputs/body-ch34-b0bcf02c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/inputs/body-ch5-0009a4fe.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/inputs/body-ch6-32c03c1d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/inputs/ch7-5eb8bad0.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r02", "rules": "bd09d2a4b7ff84ca", "unit": "seam", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "body-ch34": "b0bcf02cbb66d05a509f1e08572f004f040c3f120097809f26db4f9de4cdb55e", "body-ch5": "0009a4fea592375cef7bbe3c8432d136f233e0ddb05902575a3f8004294001d3", "body-ch6": "32c03c1d51a3bbee5edd76275a07445adb10b95b5541e702eb4d594168c67e7a", "ch7": "5eb8bad0e2ceda900a40e8a661266242c8acb3e82201bb9b94886374c250ae54"}} -->
## Findings
- [P2] §4 — §4.5 的「测试路径（inline）」把 riscv64 测试载体一并归入 inline，与 §4.4「riscv64 测试载体不是这种」及 §3.1「x86_64/aarch64 走 inline、riscv64 直接调 arch_boot」的两类分法相抵触，四形态分类前后不一致。 — 把 §4.5 的「测试路径（inline）」改为「测试路径（载体）」，或把 riscv64 行单列并注明低装高进、非 inline，与 §4.4/§3.1 对齐。 — 依据: §4.4, §3.1
- [P2] §3 — §3.7 以「§2.4 的三处反向推演」交代换栈与跳转的固定次序依据，但 §2.4 没有反向推演段落或该措辞，指引落空。 — 删去「的三处反向推演」，改为指向 §2.4 实际论述的换栈与跳转次序（换栈须在 call 之前、两条指令成对不返回）。 — 依据: §2.4, §3.7
- [P3] §3 — §3.0 缩写表的「定义节」列有两处落空：LMA/VMA 指向 §3.1，但 §3.1 只使用不定义（定义在 §1.1）；wire/v1 arena 指向 §3.3/§3.8/§4.5，三节都只使用，定义只在本表行内。 — 把 LMA/VMA 的定义节改为 §1.1，wire/v1 arena 改为「本表」或在其定义节补一句定义。 — 依据: §3.1, §3.3
- [P3] §3 — §3.6 与 §4.5 两次使用缩写 EBS 而未定义，前文写的是全名 ExitBootServices，首次出现处读者无法从文中解析该缩写。 — 在 §3.6 首次出现处写 ExitBootServices（EBS），或两处统一改用全名。 — 依据: §3.6, §4.5
- [P3] §5 — §5 小结把「其余部分覆盖项」列成 M1/M3/M4/M7/M9/M11，漏掉 §5.4 明列为部分覆盖的 M14，摘要清单与原文不一致。 — 在 §5 小结括号里补上 M14，与 §5.4 的七项部分覆盖清单一致。 — 依据: §5.4, §5.0
- [P3] §6 — §6.1 第 4 行把「只跳不切」标为 §2.4 的说法，但 §2.4 没有这一措辞，只写了换栈须在 call 之前、不能挪进 kmain 内部。 — 去掉引号改为直接叙述，或改引 §2.4 的原话「换栈只能前置在 call 之前的入口汇编里」。 — 依据: §2.4, §6.1

## Verdicts
- §1 OK — §1.1, §1.2, body-ch12:§1.0
- §2 OK — §2.1, §2.8, body-ch12:§2.8
- §3 OPEN — 依据: §2.4, §3.7
- §4 OPEN — 依据: §4.4, §3.1
- §5 OK — §5.0, §5.4, body-ch5:§5.4
- §6 OK — §2.4, §6.1, body-ch6:§6.1
- §7 OK — §7.1, §7.5, ch7:§7.1

## Probes
- 跳读点: §2.3 建表五步与 §4.3 建根次序可跳读，§4.5 状态表收束主线。
- 结构判定: 七章按概述、C 事实、设计、实现、测试、诊断、参见递进，章间有交接句。
- 章末结论: §1.4、§2.8 与 §3–§6 小结均回到 J1–J4 和主线，无需重读正文。
- 孤儿概念: §3.6 与 §4.5 的 EBS 未定义；其余缩写 DM、L0–L10、M1–M14 均有落点。

SUBAGENT WORK END
