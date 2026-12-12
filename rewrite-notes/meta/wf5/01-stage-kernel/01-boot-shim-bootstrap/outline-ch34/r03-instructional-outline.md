<!-- wf5 {"body_sha": "84431025ccbfc0372ea1b005ce36b92df256296c8e4b5cc85951a09c25acfea3", "commit": "3efb8c1af2889475d69f377c2816395adabcb24c", "dispatch": "ses_wf501bootoutline03instrubea661951a38", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r03-102d4d28/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r03", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "601c4a3bc94323beae1d5763c532457b75efb85195bd311433c0c4ad535ee128", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §4.1 — “沿用 §3.6 的‘文件通路/直核通路’分类”引用了 §3.6 从未使用的名称：§3.6 用“三条生产链/两条直核辅助面”，§3.1 用“跨镜像通路/直核通路”，读者会以为是第三套分类。 — 最小修法：改为“沿用 §3.1 的跨镜像/直核两分，§3.6 的 3+2 只是路径计数”，或在 §3.1 一次定名后全篇照用。 — 依据: §3.1, §3.6
- [P3] §4.2 — 教学要点“校验在 EBS 后”与动作 ①“读 kernel ELF 并验布局”以及 EBS 前的区间断言相冲突，容易被读成所有校验都在 EBS 后。 — 最小修法：限定为“交接载荷的成对校验（`cross_validate_config_dtb`/`assert_bootstrap_outside_memmap`）在 EBS 后；ELF 布局校验在装载前”。 — 依据: code:§Ch4. 衔接声明

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — code:§Ch1. 核心抽象, code:§Ch4. 衔接声明
- §本质 / 大纲原则 OK — code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §构件声明 OK — §本质 / 大纲原则
- §Ch3 大纲（设计决策） OK — code:§Ch3. 决策清单
- §3.1 OK — fact#F1, fact#F4
- §3.2 OK — code:§Ch3. 决策清单, code:§Ch1. 核心抽象
- §3.3 RESOLVED — F-ff2344e2bdbd — "P-6-B：`AddressDomain::Virtual` 保留为 wire tag 1，普通记录由来源门拒绝"
- §3.4 OK — code:§Ch2. 四条不变量
- §3.5 OK — code:§Ch3. 决策清单
- §3.6 OK — code:§Ch3. 决策清单, fact#F3
- §3.7 OK — code:§Ch2. 四条不变量
- §3.8 OK — code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — code:§Ch4. 衔接声明
- §4.1 OK — code:§Ch4. 衔接声明
- §4.2 OK — code:§Ch4. 衔接声明
- §4.3 OK — code:§Ch3. 决策清单
- §4.4 OK — code:§Ch2. 四条不变量
- §4.5 OK — code:§Ch2. 四条不变量
- §4.6 OK — code:§Ch2. 四条不变量
- §4.7 OK — fact#F1, code:§Ch4. 衔接声明
- §4.8 OK — code:§Ch4. 衔接声明
- §4.9 OK — code:§Ch4. 衔接声明
- §审查 OK — §本质 / 大纲原则

## Probes
- 前置缺口: 无未闭合项；最长依赖边是 §3.4 的 D-I3 → §3.7 门链，§3.4 讲什么已就地说明 BootStorage 只拥有交接数据表，未出现使用未讲概念。
- 最强结构风险: §3.2.1 单节同时承载类型分工、字段台账、内核位置标量与 P-7 收窄，工作记忆负荷最高；仍成立的理由是它按“类型→字段→接口”三层展开，且 §3.2.2 已把参数表拆出，读者可分段消化。
- 回读: §4.1 的 `resume_additive` 需要回读 §4.6 的换手小节才能对上“加性续接”；两节相邻，回读成本可接受。
- 三架构判定: §3.3 与 §3.6 两行都带节号并点明“实现各异、语义同一”，§3.3 把差异限定在页对齐，§3.6 把差异限定在取件面。

SUBAGENT WORK END
