<!-- wf5 {"body_sha": "f330d9f7aff692bdf5140ad37a2bd27cdebf9289bfd7de2326a239bcd5a98d84", "commit": "97171c06995295dec72eace4d666534bc7d7274f", "dispatch": "ses_wf501bootoutline01reader522ad0a672f5", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch5/r01-5db2d67e/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r01", "rules": "cfea16e1578182cf", "unit": "outline-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P0] §5.3 — 本节把「有一条本 authority 记录但该子集不覆盖 map、覆盖由另一 authority 的记录补足」当作尚未覆盖的分支，但 kernel_info.rs 已有 test_validate_requiring_sources_does_not_borrow_another_inputs_coverage（以及 test_validate_requiring_sources_rejects_undercovering_authority_records）覆盖它，这个示范会落成一条重复测试。 — 把示范换成真正未被覆盖的分支，并锚到对应的 #[test]（现锚点 validate_requiring_sources 在同文件有两处同名实现，无法唯一定位）。 — 依据: §5.1, code:§Ch2. 四条不变量
- [P1] §5.1 — 「UEFI 腿的例外」用了禁用词「腿」。 — 改为「UEFI 通路的例外」。 — 依据: §5.1, §本质 / 大纲原则
- [P3] §5.1 — 矩阵的指路不齐：设计侧不变量写作 I1–I4（设计文档为 D-I1–D-I4），I4 的证据只写「check_boot_postconditions 的拒绝用例」而不点名测试。 — 改用 D-I1–D-I4，并点名对应的 postcondition #[test]。
- [P3] §5.4 — 代码锚点落在 test-memmap 测试内核的 main，只代表门 ① 的一个被测内核，撑不起本节「门链分类与顺序」的学会目标。 — 改锚到 os/qemu-tests/run_all.sh 或 test-riscv64-uboot-shim.sh 的文件级锚点，或补一个门脚本锚点。
- [P3] §本质 / 大纲原则 — 「四条不变量」没说是设计侧 D-I1–D-I4 还是正文 §1.2 的接收侧 I1–I4，两套编号同名不同义。 — 在本质句里点明是设计侧交接不变量，或直接写 D-I1–D-I4。
- 盲重建分歧: 无（重建节序与大纲一致，依赖边见 Probes）

## Verdicts
- §01-boot-shim-bootstrap — Ch5 大纲 OK — §本质 / 大纲原则, §构件声明
- §本质 / 大纲原则 OK — §Ch5 大纲
- §构件声明 OK — §Ch5 大纲
- §Ch5 大纲 OK — §5.1, §5.2
- §5.1 OPEN — 依据: §本质 / 大纲原则
- §5.2 OK — §5.1, §5.4
- §5.3 OPEN — 依据: code:§Ch2. 四条不变量
- §5.4 OK — §5.2, §5.5
- §5.5 OK — §5.1, §5.4
- §5.6 OK — §5.2
- §审查 OK — §本质 / 大纲原则

## Probes
- 盲重建: 只按本质与知识点重建的顺序是 证据矩阵 → 证据类别边界 → 机制反推新证明问题 → 真机门链 → 缺口三态 → 无效证据反例，与实际节序完全一致；实际检验的依赖边 §5.1 → §5.3、§5.4 → §5.5 都前向成立，分叉后果: 无。
- 读者问句: §5.1 的 I1–I4 来自 Ch1/Ch2（已给）；§5.2 问真机门细节而本节明说留给 §5.4；§5.3 依赖 §5.1 矩阵（已给）；§5.4 依赖 §5.2 边界（已给）；§5.5 用的 test-paging-enable 在 §5.4 已给；§5.6 回指 §5.2（已给）——没有依赖出现在使用之后。
- 越界: 无（未发现契约禁止的内容，也没有漏写的契约项；§5.4 的门清单仍属测试范围）。
- 构件声明: 章首第一句给出章角色，小结理由可核对，术语候选两条都必要，失败对照只声明为无且 §5.6 明确不是设计失败对照；四项都不是模板句。
- 三架构: §审查 写明「实现各异、语义同一」，并说明本章不引入新语义，满足对照要求。
- 最强结构风险: §5.3 的示范前提与现状不符（已作 P0）；节序层面没有 H1–H3 级风险。

SUBAGENT WORK END
