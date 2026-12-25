<!-- wf5 {"body_sha": "19962ecd5f3400b99a0da804a1046be32216ec470f3ebe8bf7a199b984d3f40d", "commit": "91a678acff4626eb69b6625b8b6dad2ff9a92ab6", "dispatch": "ses_wf502highebodych507instrue0763213830e", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r07-01d0c30f/artifact/body-ch5-0009a4fe.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r07-01d0c30f/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r07", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch5", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §小结 — 部分覆盖项清单只列 M1/M3/M4/M7/M9/M11，漏掉 §5.4 已标为「部分覆盖」的 M14，读者按小结回查会漏一项 — 在清单补上 M14，与 §5.4 的七项一致 — 依据: §5.4, outline-ch5:§5.4
- [P3] §5.0 — 前置基础写「阅读本节前需要以下基础」且只列第 4 章完整启动路径，但正文多处依赖 §2.1、§2.5、§3.3、§3.5 等前章机制，`_kern_offset`、`AT()` 也未在章内定义 — 改为「阅读本章前」，并补上第 2–3 章相关机制（§2.1–§2.5、§3.1–§3.7） — 依据: §5, §5.0, outline-ch5:§5.1
- [P3] §5.2 — 「去掉 L5（跨距对齐断言）会怎样」一段先写去掉 L5 后落到真机 `NoKernelPageSize`，末句又回到「连 ASSERT 一起删才轮到 L5 红」，标题假设 L5 已去掉而末句仍以 L5 存在为前提，失败层次顺序被打乱 — 按「链接期 ASSERT → 连 ASSERT 一起删才轮到 L5 红 → 连 L5 一起删才落到真机 `NoKernelPageSize`」重排，或把标题改为「跨距不 2 MiB 对齐会怎样」 — 依据: §5.2, outline-ch5:§5.2

## Verdicts
- §5 OK — 对照 §5, §5.0
- §5.0 OK — 对照 §5.0, §5.1, §5.2
- §5.1 OK — 对照 §5.1, outline-ch5:§5.1, §5.0
- §5.2 OK — 对照 §5.2, outline-ch5:§5.2, §5.0
- §5.3 OK — 对照 §5.3, outline-ch5:§5.3, §5.0
- §5.4 OK — 对照 §5.4, outline-ch5:§5.4, §5.0
- §小结 OK — 对照 §小结, §5.4, §5.0
- §术语 OK — 对照 §术语, §5.4, §5.0

## Probes
- 未落地前置: §5.0 只列第 4 章完整启动路径为前置，正文还依赖 §2.1 的 `_kern_offset` 与 §3.5 的大页阶梯等前章机制。
- 结构判定: 章首段—§5.1 宿主—§5.2 布局—§5.3 真机—§5.4 反向核对—小结/术语的节序完整，小结与术语均为章级 H3。
- 概念依赖: J1–J4 与 L0–L10、M1–M14 均在首次密集使用前给出指路或定义，入口面在 §5.3 首段定义。
- 可删句: 暂未发现不承载证据边界或定位信息的可删整句。
- 回读: §5.2 的「去掉 L5」段把真机后果写在链接期 ASSERT 与 L5 之前，读者需回读才能排出失败层次。

SUBAGENT WORK END
