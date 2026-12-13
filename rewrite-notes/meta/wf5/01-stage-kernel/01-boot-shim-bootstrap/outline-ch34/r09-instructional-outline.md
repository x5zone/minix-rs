<!-- wf5 {"body_sha": "b7e91bf21c2bfc7d4e50063f5797c90ad7fb41db6a95cb4ac0629a2533ab34eb", "commit": "b40d2e1f7483a5e4a1d9963679b1f32548e374e4", "dispatch": "ses_wf501bootoutline09instrube6da75c222b", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r09-f1403d77/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r09", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §3.6 — 同一组路径在 §3.3 写作「直核两面」、§3.6 写作「直核辅助面」与「直核两壳」、§4.1 写作「直核面」，违反「同一概念不换名」，读者会以为是不同集合 — 以「直核辅助面」为正式名，其余处统一，首次出现给一次同义括注 — 依据: §3.6, §3.3
- [P3] §4.1 — 依赖边指路不准：`establish_boot_dm` 的展开在 §4.8，括注却写「见 §4.6」，读者沿边会落到只讲 arena 与 bump 换手的节 — 把括注拆成「`store_kernel_info`/`resume_additive` 见 §4.6；`establish_boot_dm` 见 §4.8」 — 依据: §4.1, §4.8

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §本质 / 大纲原则, code:§Ch1. 核心抽象
- §构件声明 OK — §构件声明, §Ch3 大纲（设计决策）
- §Ch3 大纲（设计决策） OK — §Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — §3.1, fact:fact#F4
- §3.2 OK — §3.2, code:§Ch3. 决策清单
- §3.3 OK — §3.3, code:§Ch2. 四条不变量
- §3.4 OK — §3.4, §4.6
- §3.5 OK — §3.5, §4.3
- §3.6 OK — §3.6, §4.1
- §3.7 OK — §3.7, code:§Ch2. 四条不变量
- §3.8 OK — §3.8, §构件声明
- §Ch4 大纲（实现） OK — §Ch4 大纲（实现）, §4.1
- §4.1 OK — §4.1, §4.8
- §4.2 OK — §4.2, §3.7
- §4.3 OK — §4.3, §3.5
- §4.4 OK — §4.4, §4.5
- §4.5 OK — §4.5, §4.4
- §4.6 OK — §4.6, §3.4
- §4.7 OK — §4.7, fact:fact#F2
- §4.8 OK — §4.8, §4.1
- §4.9 OK — §4.9, §3.8
- §审查 OK — §审查, §构件声明

## Probes
- 构件声明: 四项逐章核对（首句角色、小结理由、术语候选、失败对照位置）均有实质内容；失败对照只在 Ch3.8，与模板一致，未判 HARD。
- 前置缺口: §4.1 的接收链依赖 §3.6 的 3+2 分组与 §3.7 的 D-I4 门序；§4.1 开头若不复述分组与门序，读者要回翻 Ch3 才能跟上链。
- 最强结构风险: §3.2.1 单节承载类型分工、字段台账、GET_* 接口与 32B/88B ABI 四事（依赖边 §3.2.1→§3.2.2）；仍成立，因为教学要点已排定「反例→台账→接口单列」的展开顺序，且参数语义由 §3.2.2 接走。
- 三架构对照: §3.3 与 §3.6 各有一行 `三架构:`；§3.3 的三处差异（页对齐、按通路占用、4 GiB 截断）都带 C 侧对照，§3.6 明确「实现各异、语义同一」，未见只并列机制。

SUBAGENT WORK END
