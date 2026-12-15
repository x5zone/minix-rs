<!-- wf5 {"body_sha": "8c12e2eb398884cdc138bfc8bee3778a347cfac9fae0f7c82b6a5834a156bce5", "commit": "97171c06995295dec72eace4d666534bc7d7274f", "dispatch": "ses_wf501bootoutline01instru2cab50d3d8bd", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch5/r01-5db2d67e/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r01", "rules": "cfea16e1578182cf", "unit": "outline-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P0] §5.3 — 示范称「混合 authority 覆盖」分支尚未覆盖，但 `test_validate_requiring_sources_does_not_borrow_another_inputs_coverage`（`os/libs/minix-boot/src/kernel_info.rs`，authority=DTB，一条 DTB 记录加两条 UEFI 记录）已覆盖该分支，`memmap_source` 里也有 authority 过滤的单位测试；照此示范会把重复测试当成新问题。最小修法：先 grep 测试名；若确实要单位级混合记录用例，就写明 validate 级已覆盖、只缺单位级，否则换一个真实缺口。依据: §5.3, code:§Ch2. 四条不变量
- [P1] §5.1 — 「UEFI 腿的例外」用了禁用词「腿」（leg 的直译），命中 SL-12 词表。最小修法：改为「UEFI 通路的例外」。依据: §5.1, §本质 / 大纲原则
- [P2] §5.1 — 设计侧不变量写作 I1–I4，但设计文档固定命名为 D-I1–D-I4，正文 §1.2 已用 I1–I4 指接收侧；括注承认同名不同义，读者却要同时记两套编号。最小修法：Ch5 全篇（含 §5.2 的引用）统一用 D-I1–D-I4。依据: §5.1, code:§Ch2. 四条不变量
- [P2] §5.1 — 讲什么承诺给每条不变量正反两类证据，实际只罗列测试名，没有标出哪条是反例，I1 一行也没有列出反向证据，而 学会什么 要求读者完成这一分类。最小修法：按 D-I1–D-I4 分行，每行标「正向 / 反例 / 尚不能支撑」。依据: §5.1, §本质 / 大纲原则

## Verdicts
- §01-boot-shim-bootstrap — Ch5 大纲 OK — §01-boot-shim-bootstrap — Ch5 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §本质 / 大纲原则, code:§Ch1. 核心抽象
- §构件声明 OK — §构件声明, §审查
- §Ch5 大纲 OK — §Ch5 大纲, §5.1
- §5.1 OPEN — 依据: §5.1, §本质 / 大纲原则
- §5.2 OK — §5.2, code:§Ch2. 四条不变量
- §5.3 OPEN — 依据: §5.3, code:§Ch2. 四条不变量
- §5.4 OK — §5.4, §审查
- §5.5 OK — §5.5, §5.4
- §5.6 OK — §5.6, §5.2
- §审查 OK — §审查, §5.4

## Probes
- 前置缺口: code:§Ch2. 四条不变量 只有不变量判据与失败落点，没有测试证据清单；§5.1 的矩阵只能从 os/ 的测试名反推，正文要自建一一对应表。
- 结构判定: 依赖边 §5.1 → §5.3 → §5.4 → §5.5 成立；最强结构风险是 §5.1 一节的证据密度，但 教学要点 的「先讲失败、再给测试名」顺序能兜住。
- 回读: §5.2 对 §5.4 的前向指引有术语候选垫底，不算悬空概念。

SUBAGENT WORK END
