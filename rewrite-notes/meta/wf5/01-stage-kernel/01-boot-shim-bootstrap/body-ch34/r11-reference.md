<!-- wf5 {"body_sha": "de1c1b6be7a58fc7a7b7bac8d9be2f0a0401a87f95ea0e907e68598d972489ce", "commit": "87812b5cc1edc8c5056dd143fb0c87174f9a446b", "dispatch": "ses_wf501bootbodych311refere6cb1abaf128e", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r11-5ea391e0/artifact/body-ch34-8b1f0b99.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r11-5ea391e0/reference.prompt.md": 1.0}, "role": "reference", "round": "r11", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §3.2 — §3.2.2 声明的「十二处」数不齐：开头算「主表十处，表后另列前导空白与 `cttyline`/`cttybaud` 两处，合计十二处」，段末却写「另两处 `cttyline`/`cttybaud`」——前导空白被漏掉、两个键又被拆成两处，两种读法都对不上十二 — 统一分项口径（如「主表十处 + 前导空白 + `cttyline`/`cttybaud` 合计一处」），两处措辞一致 — 依据: §3.2, outline-ch34:§3.2
- [P3] §3.3 — §3.3 第 3 段开头说「投影前有三条判据，另加一条 [ARCH] 架构差异」，同段末尾又给出「另一条 [ARCH] 差异」（地址上限），实际是两条 [ARCH]，开头少算一条 — 开头改为「另加两条 [ARCH] 差异」，或把地址上限并入同一条列举 — 依据: §3.3, outline-ch34:§3.3
- [P3] §3.4 — §3.4.1 给出「信封从 184 缩到 160（这是 v8 的数字；当前 v10 为 128 B）」，而 `v9` 只在 §3.2.3 的一句命名约定里出现，全章没有一处能查到各版本增删了什么、信封多大 — 在 §3.4.1 补一行微缩版本索引（v7→v8 −24 B 到 160；v8→v9；v9→v10 到 128 B），或在 §3.2.3.1 立表后由此回指 — 依据: §3.4, §3.2
- [P3] §4.4 — §4.4 说共享校验体覆盖 `memmap`、`reserved_regions`、`boot_modules`、`platform_sources`、`param_buf`、`source_records` 与 `kern_size`/`kern_phys_base`「两个跨度字段」共「九个字段」，但句中只列了八个，`kern_virt_base` 只在下一分句作为单独检查出现 — 把 `kern_virt_base` 也列进覆盖清单并注明下界另由 `check_boot_postconditions` 查，或改写成「八个字段 + 单独检查的 `kern_virt_base`」 — 依据: §4.4, §3.7

## Verdicts
- §3 OK — §3. Rust 设计决策, outline-ch34:§Ch3 大纲（设计决策）
- §3.1 OK — §3.1, outline-ch34:§3.1
- §3.2 OPEN — 依据: §3.2, outline-ch34:§3.2
- §3.2 RESOLVED — F-75efc832ea4b — "已删字段的去向见本节上方的 23 字段表"
- §3.3 OK — §3.3, outline-ch34:§3.3
- §3.4 OK — §3.4, outline-ch34:§3.4
- §3.5 OK — §3.5, outline-ch34:§3.5
- §3.6 OK — §3.6, outline-ch34:§3.6
- §3.7 OK — §3.7, outline-ch34:§3.7
- §3.8 OK — §3.8, outline-ch34:§3.8
- §4 OK — §4. 实现详解, outline-ch34:§Ch4 大纲（实现）
- §4.1 OK — §4.1, outline-ch34:§4.1
- §4.2 OK — §4.2, outline-ch34:§4.2
- §4.3 OK — §4.3, outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — §4.4, outline-ch34:§4.4
- §4.5 OK — §4.5, outline-ch34:§4.5
- §4.6 OK — §4.6, outline-ch34:§4.6
- §4.7 OK — §4.7, outline-ch34:§4.7
- §4.8 OK — §4.8, outline-ch34:§4.8
- §4.9 OK — §4.9, outline-ch34:§4.9

## Probes
- 缺数字: §3.3 的 `SourceRecord` 11 字段表只给分组与作用，没给各字段的 wire 宽度，72 B 总长在表内无法核对。
- 回读: §4.6 的 bump 换手要同时回读 §3.4.2 的注册表、§3.2.3.1 的信封偏移与 §4.6 的 `resume` 段，三处各有一半答案。
- 结构判定: 20 个位置的小节标题与回指稳定、门与路径都有汇总表；参考式查阅总体可行，主要摩擦是版本演进数字与个别分项计数。

SUBAGENT WORK END
