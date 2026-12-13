<!-- wf5 {"body_sha": "1f8f5a498de43cfee2d2a5e18736b31f378592a57f6a1001b2eeb8da915ff3ab", "commit": "50ff80a7e39bb2e0164b3b50de14db576439f9c4", "dispatch": "ses_wf501bootoutline10instrud00ac19c2864", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r10-a52b12f1/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r10", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §3.3 — 讲什么只说 authority 由「声明」给出，没有讲来源与未知值处理（跨镜像面只从信封取 0/1、未知值拒绝；两条直核面按构造直接传），读者学完答不出「authority 从哪里来、伪造 2 会怎样」。 — 补一句三种来源与未知值拒绝，并在学会什么加一条对应问法。 — 依据: code:§Ch2. 四条不变量
- [P2] §Ch4 大纲（实现） — 五行表里两条直核辅助面的准备序列（`dtb_blob_aligned`/`dtb_bounded`/`dtb_magic_ok`/`dtb_len_ok`/`fdt_layout::validate` → `Fdt::new`/`DtbMemoryMap` → `fdt_table_pa`/`table_magic_ok` → `bump_alloc_pages` × 3 → `place_modules` → `fill_*`）只出现在表里，§4.1–§4.9 没有一节把它列为讲什么，也没有覆盖设计 Ch4 末尾「哪些 halt 臂由 QEMU/宿主谓词兜底、哪些只能代码审阅」的失败说明，五条发送侧里的两条直核路径只有索引没有展开。 — 在 §4.3 后增一节「直核辅助面：DTB 几何、模块摆放与失败覆盖」（或并入 §4.6），表只留索引。 — 依据: code:§Ch4. 衔接声明, code:§Ch3. 决策清单
- [P3] §4.2 — 九动作与五行表给的是同一序列的两份不同清单：表在 pair_and_classify 之前有 preflight_dtb（同一 fill_map_tables 重试循环内），九动作只写「分类并 ExitBootServices」，读者对不上。 — 在动作 ⑧ 点名 preflight_dtb 并说明 NeedBiggerBuffer 重试，或把表里的 preflight_dtb 删去，两处统一颗粒度。 — 依据: §4.2, §Ch4 大纲（实现）
- [P3] §构件声明 — Ch4 小结的「run_self_boot → arch_boot（DTB 解析、发布、halt 出口）」把 DTB 解析挂在 arch_boot 后面，而 §4.1 与五行表都把 DTB 解析放在 run_self_boot 的准备段，归属读起来相反。 — 按箭头分段写清：run_self_boot（DTB 解析与填表）→ arch_boot（发布）→ arch_boot_finish（公共尾与 halt 出口）。 — 依据: §4.1, §Ch4 大纲（实现）

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — §本质 / 大纲原则, §构件声明
- §本质 / 大纲原则 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §构件声明
- §构件声明 OK — §本质 / 大纲原则, §Ch3 大纲（设计决策）, §Ch4 大纲（实现）
- §Ch3 大纲（设计决策） OK — §3.1, §3.8
- §3.1 OK — §本质 / 大纲原则, fact:fact#F4
- §3.2 OK — §本质 / 大纲原则, code:§Ch3. 决策清单
- §3.3 OPEN — 依据: code:§Ch2. 四条不变量
- §3.4 OK — code:§Ch2. 四条不变量, §3.7
- §3.5 OK — code:§Ch3. 决策清单, §3.6
- §3.6 OK — code:§Ch3. 决策清单, §3.1
- §3.7 OK — code:§Ch2. 四条不变量, §3.8
- §3.8 OK — code:§Ch2. 四条不变量, §3.7
- §Ch4 大纲（实现） OPEN — 依据: code:§Ch4. 衔接声明, code:§Ch3. 决策清单
- §4.1 OK — §Ch4 大纲（实现）, §3.6
- §4.2 OK — §Ch4 大纲（实现）, §3.3
- §4.3 OK — §3.5, §Ch4 大纲（实现）
- §4.4 OK — §3.2, code:§Ch2. 四条不变量
- §4.5 OK — §3.3, §4.4
- §4.6 OK — §3.4, §4.1
- §4.7 OK — fact:fact#F1, code:§Ch4. 衔接声明
- §4.8 OK — code:§Ch4. 衔接声明, §4.1
- §4.9 OK — §3.8, §4.7
- §审查 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则

## Probes
- 前置缺口: §4.1 先用了 store_boot_report / store_kernel_info / resume_additive（分别到 §4.4/§4.6 才展开），回指已写明，属可接受的路线图式前置引用。
- 最强结构风险: §Ch4 五行表先给出两条直核路径的完整符号序列，而 §4.1–§4.9 只展开 UEFI 与接收侧；因为直核路径的入口、接收与 DM 边界仍有 §4.1/§4.4/§4.8 兜底、失败出口在表中有 halt/panic，所以记 P2 而非 H1。
- 回读: §3.3 的讲什么是一句长句，回读两次才分出「两表语义 / 来源审计 / 权威过滤」三层。
- 结构判定: 概念依赖图成立（§3.1→§3.2→§3.3→§3.4→§3.5→§3.6→§3.7→§3.8；Ch4 表→§4.1→§4.2/§4.3→§4.4→§4.5→§4.6→§4.7→§4.8→§4.9），无逆序。

SUBAGENT WORK END
