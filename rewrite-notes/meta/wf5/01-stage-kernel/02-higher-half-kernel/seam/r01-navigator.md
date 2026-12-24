<!-- wf5 {"body_sha": "e4a6d9ff9510f439d32955bfefa9ed81ac1a8d24f0ce515d8fd31b0c6000708d", "commit": "e2da8cc99bff244a399bf17eb4c58f82a44ea650", "dispatch": "ses_wf502higheseam01navigae87be64bba71", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/artifact/seam-60d08547.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/inputs/body-ch34-bf45d29b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/inputs/body-ch5-9ed63a29.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/inputs/body-ch6-0931a2de.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/inputs/ch7-367c9c1f.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r01-fd03d61b/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r01", "rules": "bd09d2a4b7ff84ca", "unit": "seam", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "body-ch34": "bf45d29b6b773a7ea26519d3baa715f291b548878089372321d08f0a243d6888", "body-ch5": "9ed63a29ee75198a9dcec94874651fa0fab64634bcab04e03c9afe4ba9720153", "body-ch6": "0931a2de9bb180bb816b3774fb01252aa40fefebb437e48f42c6c069daa5c82c", "ch7": "367c9c1f8fcdac896362bbffbfc8c64d4f7b14ecfbb0e0b0fa22704305847e2b"}} -->
## Findings
- [P2] §3 — 章首段“本章按三条线展开”只覆盖 §3.1–§3.3，与 §3.4–§3.8 的五个设计小节（大页 trait、跨距收口、建根、成对跳转、接收路径）对不上，读者按首段建本章地图会漏掉后五节 — 最小修法：改写章首段把 §3.4–§3.8 纳入路线，或按 J1–J4 四线统摄全章并与 §3.0 的映射一致 — 依据: §3.0, §3.4, §3.6, §3.7, §3.8
- [P3] §5 — §5.4 与 §5 术语都称“与第 3 章 M-1–M11 决策编号不是同一套”，但 §3 全章没有 M- 编号的决策条目，读者按指路回查会落空 — 最小修法：删去这处对不存在的第 3 章编号体系的对照，只保留 M1–M13 是 §5.4 行号的说明 — 依据: §5.4, §3
- [P3] §2 — §2.3 的“回溯器与防环终止见 §4.4”把读者引到 §4.4，而 §4.4 只讲换栈跳转的清帧指针（一句“给回溯一个确定的终点”），没有回溯器或防环终止的内容 — 最小修法：把括注改指实际覆盖处（§5.3 的 fp_zero 判定）或删去，并把“回溯链止于 0”留在本句说清 — 依据: §2.3, §4.4
- [P3] §3 — §3.2 的括注“（D2-09）”在 §3.0 的缩写表与全章均无定义，成为孤立的内部编号 — 最小修法：删除该括注，或改为正文可核对的表述（如“按本仓约定不再声明 repr(C)”） — 依据: §3.2, §3.0
- [P3] §7 — §7.5 首段说“三张 C→Rust 表冲突时”的优先序，但 §7.5 只有一张表，另一张可对应的 §4.6 对照表也未标明属于“三张”，读者无法对数 — 最小修法：点名是哪三张表（或改为“本表与其他对照表冲突时”） — 依据: §7.5, §4.6
- [P3] §1 — §1.3 承诺“五条路径的计数只在 01 篇”，但 §4.5 的 4.5.1 小节与 §7.5 的 kmain 行又分别写出“五条”计数，边界口径自相矛盾 — 最小修法：把 §1.3 改为“计数以 01 篇 §3.6 为准、本篇不展开”，或删掉后两处的具体数字改为指路 — 依据: §1.3, §4.5, §7.5
- [P3] §6 — §6.2 第一组注释提到“x86_64 的 .lrodata.* 已在 R4 收进 .rodata”，R4 在 §6.0 与全章均无定义，读者不知道是哪一轮/哪条修改 — 最小修法：改为可核对的当前事实表述（如“现行脚本已把 .lrodata 收进 .rodata，见 §4.1”） — 依据: §6.2, §6.0

## Verdicts
- §1 OK — 对照 §1.1, §1.2, §1.3
- §2 OK — 对照 §2.0, §2.3, §2.4
- §3 OPEN — 依据: §3.0, §3.4, §3.6, §3.7, §3.8
- §4 OK — 对照 §4.0, §4.1, §4.5, §4.6
- §5 OK — 对照 §5.0, §5.2, §5.4
- §6 OK — 对照 §6.0, §6.1, §6.2
- §7 OK — 对照 §7.1, §7.4, §7.5

## Probes
- 跳读点: §7.5 符号速查表——按符号反查 C↔Rust 对应与相关章节，主线首读可跳过，查符号时再回读
- 结构判定: 七章按 概述→C 源码→设计→实现→测试→诊断→参见 推进，章首导读给路线，§2.0 交代 §2.6 跳号，节序可跳读
- 回读: 从 §2.3 按“见 §4.4”回读只找到清帧指针的一句，回溯器与防环终止在本篇没有落点

SUBAGENT WORK END
