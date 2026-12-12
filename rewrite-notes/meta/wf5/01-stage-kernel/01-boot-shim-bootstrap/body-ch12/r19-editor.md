<!-- wf5 {"body_sha": "5e752b9b8cdefd2519fabdecc84420a73abbe0e7eab781460d56b864e22b03b2", "commit": "03fe3d35af6f30d3663f664fa4693e02eb7b66af", "dispatch": "ses_wf501bootbodych119editor98434bba07a6", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r19-f34c768a/artifact/body-ch12-20de77e6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r19-f34c768a/editor.prompt.md": 1.0}, "role": "editor", "round": "r19", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.1 — 末句“三个对象的产生者与窗口差异已在上文逐项说明；字段级对应见 §2.2。”只做转场，删掉不影响任何事实 — 删除该句，直接进入 §1.2 — 依据: outline-ch12:§1.1
- [P2] §1.2 — 表后四段逐条复述表格的判据与破坏形态（I1/I2/I3/I4 的“关键是…”、I3 的“破坏形态见上表”），同一节把同一组判据读两遍 — 保留表作为判据的唯一出处；四段合并为一段，只写表外的新信息（为何两次复制构成交接、为何 assert+memcpy 是全有全无、cstart 作为下游边界的位置），删去复述句 — 依据: outline-ch12:§1.2
- [P2] §1.3 — 首段与末段重复同一项归属声明（路径的命名/分类/完整身份与数量归 Ch3 §3.6），末段还把 Ch3 §3.5 的“取件抽象”未加解释地带进 Ch1 — 只保留首段一次范围声明（补上“不代表全集，完整身份与数量见 Ch3 §3.6”），末段只留“本节只对照两条真实路径与一条示意行”；“取件抽象”写成“数据获取（取件）抽象，见 Ch3 §3.5” — 依据: outline-ch12:§1.3
- [P2] §2.2 — 讲 bootstrap 的那一段一句里塞入 add_memmap/cut_memmap、bootstrap 段范围、02 篇与 08 篇的归属，并把 02 篇的“低侧 unpaged 段”写成“低端 unpaged 引导段”，读者要回读才能拆开 — 拆成两句：先写 add_memmap 追加与 cut_memmap 裁剪如何更新 memmap/mmap_size，再单写 bootstrap 段范围与回收归属，术语改用 02 篇的“低侧” — 依据: outline-ch12:§2.2, fact:fact#F5
- [P3] §2.2 — 同一对象在 Ch1/§2.0 叫“最终全局”，§2.2 的结论与表行改叫“最终副本”，读者容易当成两个东西 — 统一为“最终副本（`.usermapped` 全局）”或“最终全局”，全文取一个 — 依据: outline-ch12:§2.2

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OPEN — 依据: outline-ch12:§1.2
- §1.3 OPEN — 依据: outline-ch12:§1.3
- §1.4 OK — outline-ch12:§1.4
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OPEN — 依据: outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3

## Probes
- 可删句: §1.1 末句“三个对象的产生者与窗口差异已在上文逐项说明；字段级对应见 §2.2。”只做转场，删掉不影响事实。
- 未读懂处: §2.2 的“bootstrap 指 02 篇定义的低端 unpaged 引导段”要回读 02 篇才确定“低端”指低侧段；已写成 [P2]。
- 回读: §1.2 的 I4 表行把“缺省没有构造侧来源 / 未知非空名映射为 0 / NULL 穿过 strncmp”挤在一个单元格，回读一次可对齐，不影响结论。
- 结构判定: Ch1 按本质建模组织（三对象、四不变量、路径对照），Ch2 用四处 C 节选讲理论；两章小结与术语均落地，未给 HARD。
- 取证腔: §1.2 开头“判据不靠口头承诺”与“四条不变量不是口号”偏核对单语气，但本节正需要把判据说死，未单列 finding。
- 三架构: §1.3 已点明“实现各异、语义同一”，两条真实路径与一条示意路径的边界清楚。

SUBAGENT WORK END
