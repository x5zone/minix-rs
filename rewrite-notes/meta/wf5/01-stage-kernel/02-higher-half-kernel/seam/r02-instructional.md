<!-- wf5 {"body_sha": "a49833f529de08b84012b21c91c7d9fc0b63204b4c0fbb56320d4416393808ba", "commit": "44fdcad6b2450b7d5c763da6afa6b7cc944fb15c", "dispatch": "ses_wf502higheseam02instru52ef433c6fc0", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/artifact/seam-36a38f5c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/inputs/body-ch12-6b123ce0.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/inputs/body-ch34-b0bcf02c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/inputs/body-ch5-0009a4fe.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/inputs/body-ch6-32c03c1d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/inputs/ch7-5eb8bad0.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r02-7d8e1079/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r02", "rules": "bd09d2a4b7ff84ca", "unit": "seam", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "body-ch34": "b0bcf02cbb66d05a509f1e08572f004f040c3f120097809f26db4f9de4cdb55e", "body-ch5": "0009a4fea592375cef7bbe3c8432d136f233e0ddb05902575a3f8004294001d3", "body-ch6": "32c03c1d51a3bbee5edd76275a07445adb10b95b5541e702eb4d594168c67e7a", "ch7": "5eb8bad0e2ceda900a40e8a661266242c8acb3e82201bb9b94886374c250ae54"}} -->
## Findings
- [P2] §4 — §4.4 末段与 §4.5 把测试载体一概归为 inline/低装高进：§4.4 说 riscv64 测试载体都低装高进加 delta，§4.5 把测试路径统称 inline 且状态表写 riscv64 高半 VMA，与 §3.1 登记表第 3–4 行的两类 riscv64 载体（低装高进与 VMA=LMA 平铺，后者 delta 为零、PC 同址）及 x86_64/aarch64 才 inline 的划分冲突 — 最小修法：§4.4 与 §4.5 区分 x86_64/aarch64 inline 载体与 riscv64 直调载体，并补上 VMA=LMA 平铺载体 delta=0、PC 同址 — 依据: §3.1, §4.4, §4.5
- [P2] §5 — 新增 M14 后同步不全：§5 小结的部分覆盖清单仍列 M1/M3/M4/M7/M9/M11（漏 M14），且 M14 的正文位置只指 §4.3（该节明确不展开 Step 4 的 DM） — 最小修法：§5 小结清单补 M14，M14 正文位置补 §4.5（Step 3→Step 4 DM 落点） — 依据: §5.4, body-ch5:§小结, §4.3
- [P3] §3 — §3.7 引「§2.4 的三处反向推演」，但 §2.4 没有这三处反向推演的表述（该节只讲入口约定、call 位移与两种寻址） — 最小修法：改指 §3.7 自己的“三种情形会破坏它”或 §1.2 的 J4 落点，或在 §2.4 补出这三处 — 依据: §2.4, §3.7
- [P3] §6 — §6.1 诊断表引「§2.4 的“只跳不切”」，但 §2.4 全文没有“只跳不切”的讨论（该词只在 §6.1 出现） — 最小修法：改指 §1.2 J4 的“SP 未切到高半”或 §3.7 的成对契约，或在 §2.4 补该失败现场 — 依据: §2.4, §6.1
- [P3] §5 — §3.1 说两个基址由宿主测试 `bootface_bases_match_linker_scripts` 对账并指向 §5.4 的 M10，但 M10 的现有证据只列 `bootface_layout_constants_are_pinned`，未列该测试 — 最小修法：M10 证据列补 `bootface_bases_match_linker_scripts`，或 §3.1 的括号只指 §5.2 的 L9 — 依据: §3.1, §5.4

## Verdicts
- §1 OK — 依据: §1.2, §1.3, §2.8
- §2 OK — 依据: §1.1, §2.0, §2.8, §3.0
- §3 OK — 依据: §2.4, §3.1, §3.7
- §4 OPEN — 依据: §3.1, §4.4
- §5 OPEN — 依据: §5.4, body-ch5:§小结, §4.3
- §5 RESOLVED — F-4005661c523e — "本节用 M1–M14 给机制行编号；J1–J4 入口映射见 §5.0。"
- §6 OK — 依据: §2.4, §5.3, §6.1
- §7 OK — 依据: ch7:§7.1, §1.2, §4.1, §5.2

## Probes
- 未落地前置: §3.1 的 VMA=LMA 平铺 riscv64 测试载体在 §4.4 末段与 §4.5 状态表没有落地，只留低装高进一种。
- 回读: §5.4 新增 M14 后，§5 小结与 §4.3 的落点需要回读确认同步。
- 结构判定: §1 四时刻→§2 C 事实→§3 设计→§4 实现→§5 证据→§6 诊断→§7 参见的主线交接完整，跨篇边界（01/03/04/05/07）前后一致。
- 未读懂处: §3.7 的“§2.4 的三处反向推演”在 §2.4 找不到对应段落。

SUBAGENT WORK END
