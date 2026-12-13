<!-- wf5 {"body_sha": "7fe1520895e818cacc391d8c507d8be48620a17e7c53b4a6fc2e1cf5e061058f", "commit": "3fce3fc3602a1f5e5e8cafc25e15cbdbe8613aa5", "dispatch": "ses_wf501bootoutline07readerd7e52f095c8e", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r07-b73bfead/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r07", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch4 大纲（实现） — Ch4 的章节计划只在 §4.2 展开 UEFI 的九个发送动作；U-Boot shim 的 `prepare_boot`/无 EBS/`audit_source_coverage` 与两条直核面的 `run_self_boot` 几何与失败出口没有对应小节，§4.1 只给入口名，读者无法按“五条路径的发送侧”核对 4/5 的实际序列。 — 在 §4.1 补一张五路发送侧表（入口/取件/交接/结束/异常），或新增一节给 U-Boot 与直核各一段实际序列。 — 依据: §Ch4 大纲（实现）, §4.1, code:§Ch4. 衔接声明
- [P2] §3.2 — §3.2.1 的“四个类型”只给角色，没有写 `KernelInfo { report: BootReport<'static>, authority }` 与“九字段只存一份”，§3.3 才首次出现 `report.memmap`；读者无法从类型分工回答“为什么 KernelInfo 与 BootReport 分开”。 — 在 §3.2.1 加一句类型嵌套图 + 九字段清单，并写明两类型分开的理由（authority 只在构造时绑定）。 — 依据: code:§Ch1. 核心抽象, §本质 / 大纲原则
- [P2] §3.2 — §3.2.1 的台账口径混了两轴：教学要点要三列（字段/载体/理由），学会什么要三分类（wire/BootStorage/第三类），但“逐字段去向”用 `GET_MONPARAMS`/`GET_IMAGE`/`GET_KMESSAGES`/`vm_handoff` 作答；读者无法用同一张表判断新字段的载体。 — 保留字段/载体/理由三列，另加“用户态读取接口”列或一段，把 GET_* 与交接载体分开。 — 依据: code:§Ch1. 核心抽象, §3.2
- [P2] §3.3 — §3.3 说 `add_memmap`/`cut_memmap` 是“同一扣除动作”的来源；C 的 `add_memmap` 只追加区间，`cut_memmap` 才裁剪内核/模块占用，事实不符。 — 改为“`add_memmap` 追加、`cut_memmap` 裁剪”，并把扣除动作归到 `cut_memmap`/消费者。 — 依据: fact:fact#F5, code:§Ch1. 核心抽象
- [P2] §3.7 — §3.7 的门链漏了直核接收面的 `authority_has_source_record` 绑定与 `validate_view` 的 Some/None 两级，且说“四道”却列了头门/直核接收/直核发送/跨镜像接收/`kmain` 五处；读者画不出 D-I4 的完整链。 — 按 D-I4 重列门序（头门；直核发送；直核接收 `validate_before_tables` + authority 绑定 + 后置条件；跨镜像接收；`kmain` 复跑），并写清 `kmain` 是否计入“第几道”。 — 依据: code:§Ch2. 四条不变量, §3.7
- [P2] §4.1 — §4.1 说“§3.6 的 3+2 只是路径计数”，与 §3.6 要求读者解释“为什么直核辅助面不等于生产链”冲突；3+2 是按发送侧的生产/辅助分组，不是单纯计数。 — 改为“3+2 是按发送侧的路径分组，不另立分类”。 — 依据: §3.6, §4.1, code:§Ch3. 决策清单
- [P3] §4.2 — §4.2 第⑨步把 `cross_validate_config_dtb` 与 `report_memmap_source` 并列，但两者用的 DTB 不同：前者用配置表 DTB 的已拷贝（`dtb_copy::owned()`），后者用 ESP `/dumpdtb.dtb` 的 `load_dumpdtb_blob`（x86_64 为 None）；九步没有点明这个区别，读者会以为同一份 DTB。 — 在 ⑨ 区分“配置表 DTB（配置校验）”与“`/dumpdtb.dtb`（仅诊断）”，并补一句 `load_dumpdtb_blob` 的来源。 — 依据: code:§Ch4. 衔接声明, §4.2
- [P3] §3.3 — §3.3 的 P-6-B 只写“普通记录由来源门拒绝”，漏了设计里的 `UefiExcluded` 例外（仅作 provenance）；读者会以为所有非物理记录都被拒。 — 补“（`UefiExcluded` 例外仅作 provenance）”。 — 依据: code:§Ch3. 决策清单, §3.3
- [P3] §4.7 — §4.7 的语义对照只列接收侧 I1 与设计侧 D-I2–D-I4，缺 D-I1 与接收 I2–I4；读者无法判断这是完整映射还是只列有 C 对应项。 — 标明选择规则（只列有 C 对应项），或按复制/形状/顺序/来源四问成表补齐。 — 依据: code:§Ch1. 核心抽象, code:§Ch2. 四条不变量, §4.7

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 依据: §本质 / 大纲原则, §构件声明, §Ch3 大纲（设计决策）, §Ch4 大纲（实现）
- §本质 / 大纲原则 OK — 依据: code:§Ch1. 核心抽象, §3.2, §3.3
- §构件声明 OK — 依据: §3.8, §Ch3 大纲（设计决策）, §Ch4 大纲（实现）
- §Ch3 大纲（设计决策） OK — 依据: §构件声明, code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- §3.1 OK — 依据: code:§Ch1. 核心抽象, fact:fact#F4, §3.6
- §3.2 OPEN — 依据: code:§Ch1. 核心抽象, §本质 / 大纲原则
- §3.3 OPEN — 依据: fact:fact#F5, code:§Ch1. 核心抽象
- §3.4 OK — 依据: code:§Ch3. 决策清单, §3.3
- §3.5 OK — 依据: code:§Ch3. 决策清单, §3.6
- §3.6 OK — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §3.7 OPEN — 依据: code:§Ch2. 四条不变量, §3.7
- §3.8 OK — 依据: code:§Ch2. 四条不变量, §3.7
- §Ch4 大纲（实现） OPEN — 依据: §4.1, code:§Ch4. 衔接声明
- §4.1 OPEN — 依据: §3.6, code:§Ch3. 决策清单
- §4.2 OK — 依据: code:§Ch4. 衔接声明, §4.2
- §4.3 OK — 依据: §3.5, code:§Ch3. 决策清单
- §4.4 OK — 依据: code:§Ch1. 核心抽象, §3.2
- §4.5 OK — 依据: §3.3, code:§Ch4. 衔接声明
- §4.6 OK — 依据: §3.4, code:§Ch3. 决策清单
- §4.7 OK — 依据: code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §4.8 OK — 依据: §4.7, code:§Ch4. 衔接声明
- §4.9 OK — 依据: §3.8, §4.8
- §审查 OK — 依据: §3.3, §3.6, §3.8

## Probes
- 盲重建: 只按本质与各节“学会什么”重排，得到 Ch3 边界→四类型/台账→参数→内存→换手→取件→五路→门链→失败，Ch4 入口链→UEFI 九步→取件→接收→落地区→arena→C 对照→DM→边界；与现序一致，未发现跨节倒置。
- 依赖边: 实际检验 Ch3.5 → Ch3.6（`FileLoader` 抽象先于五条路径分组）与 Ch3.7 → Ch3.8（门链先于失败对照）；两处都按前置依赖排列。
- 盲重建分歧: §Ch4 大纲（实现） — 我的重建把五条发送侧单列在 §4.1 之后；大纲把 U-Boot/直核并入 §4.1/§4.3/§4.6，导致 4/5 的发送序列没有落点（见 §Ch4 finding）。
- 读者问句: §3.2 读“四个类型”时以为会看到 `KernelInfo.report` 的九字段，实际到 §3.3/§4.4 才零散出现；见 §3.2 finding。
- 读者问句: §3.2 的台账说“字段/载体/理由”三列，例子却答 `GET_MONPARAMS`/`GET_IMAGE`/`GET_KMESSAGES`/`vm_handoff`；见 §3.2 finding。
- 读者问句: §3.7 数“四道”门，实际列了头门/直核接收/直核发送/跨镜像接收/`kmain` 五处；见 §3.7 finding。
- 读者问句: §4.2 第⑨步把 `cross_validate_config_dtb` 与 `report_memmap_source` 并列，读者会以为两者用同一份 DTB；见 §4.2 finding。
- 读者问句: §4.1 说 3+2 只是路径计数，§3.6 却要读者解释“为什么辅助面不等于生产链”；见 §4.1 finding。
- 读者问句: §4.4 用 landing store，六区清单在 §4.5；先概念后清单，可接受。
- 越界: §3.1 的 UEFI/U-Boot/OpenSBI 属项目侧路径，未写成 C fact；§4.7 的 cstart 已标归 03；§4.8 的 DM 只作概念入口；未见契约禁止内容。
- 漏项: Ch4 无 U-Boot/直核发送侧序列；§3.2 无 `KernelInfo.report` 九字段清单；§3.7 无 authority 绑定；§4.2 未区分两份 DTB；均在 findings 记。
- 结构判定: 节序合同整体成立；最强结构风险是 Ch4 把“五条路径的发送侧”压成 UEFI 一条实例，属 H1 缺可检查例子。

SUBAGENT WORK END
