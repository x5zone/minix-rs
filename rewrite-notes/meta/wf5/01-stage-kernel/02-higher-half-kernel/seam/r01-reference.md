<!-- wf5 {"body_sha": "7cb9724f32633022823cbd2b84dc41011fbfc1b3c8631b473271bb2ac534f725", "commit": "e2da8cc99bff244a399bf17eb4c58f82a44ea650", "dispatch": "ses_wf502higheseam01refereb60be012231b", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/artifact/seam-60d08547.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/inputs/body-ch34-bf45d29b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/inputs/body-ch5-9ed63a29.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/inputs/body-ch6-0931a2de.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/inputs/ch7-367c9c1f.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/reference.prompt.md": 1.0}, "role": "reference", "round": "r01", "rules": "bd09d2a4b7ff84ca", "unit": "seam", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "body-ch34": "bf45d29b6b773a7ea26519d3baa715f291b548878089372321d08f0a243d6888", "body-ch5": "9ed63a29ee75198a9dcec94874651fa0fab64634bcab04e03c9afe4ba9720153", "body-ch6": "0931a2de9bb180bb816b3774fb01252aa40fefebb437e48f42c6c069daa5c82c", "ch7": "367c9c1f8fcdac896362bbffbfc8c64d4f7b14ecfbb0e0b0fa22704305847e2b"}} -->
## Findings
- [P2] §4 — §4.5 的 4.5.1 小节先写「本节不另立计数」又写「落到通路上有五条」（§7.5 亦复述「五条通路」），与 §1.3「五条路径的计数只在 01 篇」相抵触，且与 §4.5 的「四条路径」并存两种数法 — 删去 4.5.1 小节「落到通路上有五条……」句并只保留 01 篇 §3.6 指针，同步清理 §7.5「kmain」行的「五条通路」 — 依据: §1.3, §4.5, §7.5
- [P3] §4 — §4.5 的 4.5.1 小节用「3.7 的反向推演已给后果」指向 §3.7，但 §3.7 讲 HigherHalf 契约，重建根清零活动根的后果写在 §3.6 与 §3.8 — 把括注改为「§3.6/§3.8 已给后果」 — 依据: §3.8, §4.5
- [P2] §6 — §6.2 第一组注释用未定义的「R4」指代收段改动（「.lrodata.* 已在 R4 收进 .rodata」），读者无法解析也无法回到 §4.1 的收段说明 — 改为「已在 §4.1 的 .rodata 收段里收进」 — 依据: §4.1, §6.2
- [P2] §7 — §7.2 导言声明 `Makefile.inc`、`usermapped_data_arch.c`、`usermapped_glo_ipc.S` 等小文件不重复列出，紧接的清单却同时列了这三项 — 从 §7.2 清单删去这三项，或删去导言的「不重复列出」及其例子以与清单一致 — 依据: §2.1, §7.2
- [P3] §7 — §7.5 导言引「三张 C→Rust 表」却未点名哪三张（正文映射表散见 §3.1、§4.6、§7.5），且 head.S/pre_init 行给出「.bss 副本」交接却漏列实际展开它的 §4.5 — 导言点名具体表，该行相关章节补列 §4.5 — 依据: §4.5, §4.6, §7.5
- [P3] §1 — §1.3 把下一篇概括为「从 kmain 的第一条指令开始，讲保护结构的建立」，漏掉 §4.5 已明确的阶段 A「先校验与收存启动信息」，使 03 篇入口承诺与正文不一致 — 改为「从 kmain 的第一条指令开始，先校验与收存启动信息，再讲保护结构的建立」 — 依据: §1.3, §4.5
- [P3] §3 — §3.1 用「本篇的 5.2 节」指代 §5.2，与全书统一的「§5.2」坐标写法不一致 — 改为「§5.2」 — 依据: §3.1, §5.2
缺数字: §6.2 五组命令的预期输出未给 L0–L10 的断言总条数（§5.2 把 L3、L6 拆为 a/b/c 子断言，共 16 条），读者需回读 §5.2 才能对账。

## Verdicts
- §1 OK — 对照 §1.2, §1.4
- §2 OK — 对照 §2.0, §2.8
- §3 OK — 对照 §3.0, §5.2
- §4 OPEN — 依据: §1.3, §4.5
- §5 OK — 对照 §5.0, §5.4
- §6 OPEN — 依据: §4.1, §6.2
- §7 OPEN — 依据: §2.1, §7.2

## Probes
- 回读: §4.5 的 4.5.1 小节「本节不另立计数」须回读 §1.3 与 01 篇边界才能判定越界。
- 结构判定: 章间路线与 J1–J4 索引总体闭合，缺口集中在 4.5.1 小节与 §7.2、§7.5 的指路。
- 速查项: §7.5 的 head.S 行与「三张表」表述需回读 §4.5、§4.6 才能补齐。

SUBAGENT WORK END
