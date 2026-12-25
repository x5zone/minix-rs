<!-- wf5 {"body_sha": "012075b19d98910a1cec71226673f19a89d255b45921f70198ea80a7942558ed", "commit": "91a678acff4626eb69b6625b8b6dad2ff9a92ab6", "dispatch": "ses_wf502highebodych507refere85c13814427d", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r07-01d0c30f/artifact/body-ch5-0009a4fe.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r07-01d0c30f/reference.prompt.md": 1.0}, "role": "reference", "round": "r07", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch5", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.4 — J1–J4 对照表的 J4 行只列 M8、M13，漏掉同样属于换栈与跳转且标为部分覆盖的 M3（C `head.S` 的成对换栈跳转），按 J 查证据会漏行 — 最小修法：在 J4 行补上 M3（或注明 M3 属 C 侧、单独核对） — 依据: outline-ch5:§5.4, code:§Ch2. 四条不变量
- [P3] §5.4 — 机制行编号用 M1–M14，而大纲 §5.4 约定为 M1–M13，编号口径不一致 — 最小修法：把大纲 §5.4 的 M1–M13 同步为 M1–M14，或在正文说明新增的 M14 — 依据: outline-ch5:§5.4
- [P3] §小结 — 部分覆盖项列表写 M1/M3/M4/M7/M9/M11，漏掉 §5.4 已列入的 M14，单读小结会漏掉这条边界 — 最小修法：补上 M14，与 §5.4 的清单一致 — 依据: §5.4, outline-ch5:§5.4
- [P3] §小结 — 把 J4 与 J1/J2 并列为「有宿主测试或布局断言」，与 §5.0 J4 行「真机门链分架构覆盖」及 §5.3 的真机判据不符，读者会误判 J4 的证据层 — 最小修法：改为「J1/J2 有宿主测试或布局断言，J4 有三架构真机门与宿主 trait 签名测试」 — 依据: §5.0, §5.3, outline-ch5:§5.4

## Verdicts
- §5 OK — 依据: §5, §5.0；对照: outline-ch5:§本质 / 大纲原则, outline-ch5:§构件声明, code:§Ch2. 四条不变量
- §5.0 OK — 依据: §5, §5.0；对照: outline-ch5:§5.1, outline-ch5:§5.4, code:§Ch2. 四条不变量
- §5.1 OK — 依据: §5.1, §5；对照: outline-ch5:§5.1, code:§Ch3. 决策清单
- §5.2 OK — 依据: §5.2, §5.0；对照: outline-ch5:§5.2, code:§Ch4. 衔接声明
- §5.3 OK — 依据: §5.3, §5.0；对照: outline-ch5:§5.3, code:§Ch4. 衔接声明
- §5.4 OK — 依据: §5.4, §5.0；对照: outline-ch5:§5.4, code:§Ch2. 四条不变量
- §小结 OK — 依据: §小结, §5.4；对照: outline-ch5:§构件声明, code:§Ch2. 四条不变量
- §术语 OK — 依据: §术语, §5.0；对照: outline-ch5:§构件声明, outline-ch5:§5.4

## Probes
- 缺数字: §5.4 M10 的 `bootface_layout_constants_are_pinned` 与 `bootface_bases_match_linker_scripts` 未给源码路径，读者查钉住哪些常量需再搜。
- 回读: §5.3 的 `kern_high` 只在五判据表前的括注里对上 `kern_virt_base`，回查需读那一句。
- 缺数字: §5.4 M6 的「12 个变体」没有列名，对照 `ElfError` 需回 §3.2 或源码。
- 可删句: §小结第 3 条「测试计数要按当前源码复算，不沿用历史读数」偏维护说明，可删或改成读者提示。
- 结构判定: §5.0 证据地图与 §5.1–§5.4 分层齐全，查 J/M 编号通常 1–2 跳可达；未发现 P0–P2 阻断项。
- 随机抽查: 从 J3 查证据可经 §5.0 J3 行 → §5.4 J3 行 → M14/M9 行两次跳转到位。

SUBAGENT WORK END
