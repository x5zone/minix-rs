<!-- wf5 {"body_sha": "ea65bb3b94d0beef117767705717ac10edb7e575b9a12a63826e2aec9d3be479", "commit": "50ff80a7e39bb2e0164b3b50de14db576439f9c4", "dispatch": "ses_wf501bootoutline10reader018a344f42c8", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r10-a52b12f1/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r10", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P2] §4.1 — U-Boot shim 的准备段写成「EBS 前完成来源审计」，与 §3.6、Ch4 表格和设计衔接声明里的「无 EBS」矛盾，读者会以为该通路也有 ExitBootServices。 — 最小修法：改为「交付前完成来源审计」或「把投影交给 wire/内核前完成来源审计」。 — 依据: §4.1, §3.6, §Ch4 大纲（实现）
- [P2] §4.2 — 教学要点说「序列化在 EBS 前」，但 Ch4 表格把 Serializer 排在含 raw_exit_boot_services 的 pair_and_classify 之后，同一份大纲给出相反的时序。 — 最小修法：按锚点代码统一，把教学要点改成与表格一致（区分 envelope/模块/平台/参数分区在 EBS 前写入，map 分区与最终 Serializer 在 pair_and_classify 之后）。 — 依据: §4.2, §Ch4 大纲（实现）
- 盲重建分歧: §4.4 → §3.2（重建为「接收构造在类型分工之后」，与大纲一致，无分歧）

## Verdicts

- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §本质 / 大纲原则, code:§Ch1. 核心抽象
- §构件声明 OK — §构件声明, §Ch3 大纲（设计决策）
- §Ch3 大纲（设计决策） OK — §Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — §3.1, fact:fact#F4
- §3.2 OK — §3.2, code:§Ch3. 决策清单
- §3.3 OK — §3.3, code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — §3.4, code:§Ch2. 四条不变量
- §3.5 OK — §3.5, code:§Ch3. 决策清单
- §3.6 OK — §3.6, code:§Ch3. 决策清单
- §3.7 OK — §3.7, code:§Ch2. 四条不变量
- §3.8 OK — §3.8, code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — §Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OPEN — 依据: §4.1, §3.6
- §4.2 OPEN — 依据: §4.2, §Ch4 大纲（实现）
- §4.3 OK — §4.3, code:§Ch3. 决策清单
- §4.4 OK — §4.4, code:§Ch1. 核心抽象
- §4.5 OK — §4.5, §4.4
- §4.6 OK — §4.6, §3.4
- §4.7 OK — §4.7, code:§Ch4. 衔接声明, fact:fact#F2
- §4.8 OK — §4.8, code:§Ch4. 衔接声明
- §4.9 OK — §4.9, code:§Ch4. 衔接声明, fact:fact#F3
- §审查 OK — §审查, §构件声明

## Probes

- 重建结构: Ch3 语义边界 → 类型与字段台账 → 内存表与来源 → 分配器换手 → 取件抽象 → 五条路径 → 门链 → 失败对照；Ch4 入口链 → UEFI 九动作 → 取件 → 接收构造 → 六个落地区 → arena → C 对照 → Direct Map 入口 → 归属，与 §3.1–§4.9 一致。
- 读者问句: §3.2.1 读到 authority_has_source_record，完整门链要到 §3.7 才展开；该处只用来解释「为何不合并类型」，不构成节序缺陷。
- 结构判定: 最强结构风险是 §4.2 的序列化/EBS 时序，已写成 [P2]；它属于表述冲突，依赖图本身成立。
- 回读: §3.3 的 [ARCH] 取整说明需要同 §3.2.1 的 memmap 台账一起读，两处口径一致。
- 越界清单: 无；§4.8 只给 Direct Map 概念入口并明确归 02，§4.9 只列归属不展开机制。

SUBAGENT WORK END
