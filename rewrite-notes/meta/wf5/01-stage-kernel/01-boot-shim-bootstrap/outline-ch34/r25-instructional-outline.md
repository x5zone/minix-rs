<!-- wf5 {"body_sha": "061dc20a6a2051337a0d8719cddc990434aea66a9638a666aeb653f912a30202", "commit": "ac03235c9ad666b919870ee1d99c828a846dd585", "dispatch": "ses_wf501bootoutline25instru4b75c9a4b13a", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r25-6652074b/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r25", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §4.3 — P-9 的边界与验收在本节缺位：§3.2.1 的「学会什么」已把 P-9 细节指到这里，但本节「学会什么」没有 P-9，「讲什么」也只写按最后一个 PT_LOAD 裁剪，未写零字节或裁剪后为空的模块在取页前 fail-fast、不构造 len=0 的 BootModule，也未提 CE-08 要求的集成测试。 — 在「学会什么」补一条 P-9 问法（裁剪到最后一个 PT_LOAD 的 file end；空模块 fail-fast），并在教学要点点名 CE-08 的 #[test] 钉住。 — 依据: code:§Ch3. 决策清单, code:§Ch1. 核心抽象
- [P3] §3.7 — 门链只说 validate_view 是严格/宽松共用的分级辅助，没有写分级依据是「是否声明 RAM 权威」（Some 严格、None 宽松），也没写 authority_has_source_record 只比对 input_object，读者无法解释两级为何共用一条链。 — 在「讲什么」补一句括注：validate_view 按 Some/None 分级；authority_has_source_record 只做 input_object 比对。 — 依据: code:§Ch2. 四条不变量
- [P3] §3.2 — §3.2.1 的逐字段去向把 memmap 写成「留内核内部（vm_handoff）」，与 §3.3/§4.5 把 memmap 当交接字段（MEMMAP_REGION_STORE）的讲法读起来矛盾。 — 改成「不进用户态接口，仍经 wire 落 MEMMAP_REGION_STORE，由 vm_handoff 在内核内消费」。 — 依据: code:§Ch1. 核心抽象, fact:fact#F5
- [P3] §Ch4 大纲（实现） — 五路径表既在「结束」列粒度不一致（UEFI 行止于 jump_kernel_image_v1，U-Boot/直核行到 kmain），又有一批只在表内出现的符号（prepare_kernel_image_v1、jump_kernel_image_v1、raw_exit_boot_services、alloc_arena 等），无法当作可核对索引。 — 统一结束列粒度（或拆「发送结束」/「接收段」两列），并把无落点的符号在各节点名或删去。 — 依据: code:§Ch4. 衔接声明, fact:fact#F3

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — fact:pre, fact:fact#F4
- §本质 / 大纲原则 OK — code:§Ch2. 四条不变量, fact:pre
- §构件声明 OK — code:§Ch1. 核心抽象, code:§Ch4. 衔接声明
- §Ch3 大纲（设计决策） OK — code:§Ch3. 决策清单
- §3.1 OK — fact:fact#F4, fact:pre
- §3.2 OK — code:§Ch1. 核心抽象, fact:fact#F1
- §3.3 OK — code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §3.5 OK — code:§Ch3. 决策清单
- §3.6 OK — code:§Ch3. 决策清单, fact:fact#F3
- §3.7 OK — code:§Ch2. 四条不变量
- §3.8 OK — code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — code:§Ch4. 衔接声明, fact:fact#F3
- §4.1 OK — code:§Ch4. 衔接声明, fact:fact#F3
- §4.2 OK — code:§Ch4. 衔接声明, fact:fact#F5
- §4.3 OPEN — 依据: code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — code:§Ch4. 衔接声明
- §4.4 OK — code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §4.5 OK — code:§Ch1. 核心抽象
- §4.6 OK — code:§Ch1. 核心抽象
- §4.7 OK — fact:fact#F1, fact:fact#F2, fact:fact#F3
- §4.8 OK — code:§Ch4. 衔接声明
- §4.9 OK — code:§Ch4. 衔接声明
- §审查 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明

## Probes
- 前置缺口: 无阻断缺口；§4.1–§4.9 用到的 Ch3 概念（D-I1–D-I4、BootReport/wire、bump 换手、门链）都已在 §3.1–§3.8 建立，跨章引用都带 §N.M。
- 最强结构风险: §Ch4 大纲（实现）开篇五路径表在定义前集中引入约三十个符号；仍成立，因为该表只作索引，§4.1–§4.6 随后逐项展开，且 §4.2/§4.3A 明说表不替代正文。
- 结构判定: 节序成立：§3.1→§3.2→§3.3→§3.4→§3.5→§3.6→§3.7→§3.8，§4.1→§4.2/§4.3/§4.3A→§4.4→§4.5→§4.6→§4.7→§4.8→§4.9；未发现阻断级依赖倒置。
- 三架构判定: §3.3 与 §3.6 两行都带 ChN.M 和共同语义结论；§3.6 明写「实现各异、语义同一」。
- 回读: §3.2.1、§3.7、§3.8 对 D-I1–D-I4 的引用一致，未出现同名不同义。

SUBAGENT WORK END
