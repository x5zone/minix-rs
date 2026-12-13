<!-- wf5 {"body_sha": "e36a072c177875714bc80967a508f66b634513a4528c8d2a11e01e8a0fc3f860", "commit": "5317195407667e716a1c81cffe6026d8051273cc", "dispatch": "ses_wf501bootoutline20editor592b349e1d59", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r20-89019303/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r20", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §4.3 — 与 §3.5 重复规划同一张「两种取件实现的差异表」：§3.5 教学要点要「两种实现的差异表」，§4.3 讲什么又列「`FileBytes` 的借用/复制差异」、教学要点再要「对照两种实现」，而 §4.3 自称「层选择判断归 §3.5」 — 最小修法：差异表只在 §3.5 出现，§4.3 只留取件与装载解耦、生产/测试分界并引用 §3.5 的结论 — 依据: §3.5
- [P2] §4.9 — 与 §4.7 重复列 01/02/03 归属：§4.7 已写 `pre_init` 的页表函数归 02、`cstart` 归 03、`head.S` 分段，§4.9 又列「02 的页表与虚拟地址布置」「03 的 `cstart` 内部初始化」同一批事实 — 最小修法：§4.9 只保留三条 01 内部边界条件与归章判据，具体归属引用 §4.7 — 依据: §4.7
- [P3] §3.2 — 3.2.1 用 `authority` 与 `authority_has_source_record` 论证「为何不合并」，但两者的来源与门链在 §3.3、§3.7 才讲，此处没有指路 — 最小修法：加一句「authority 来源见 §3.3、门链见 §3.7」，或把不合并的论证移到 §3.3 之后 — 依据: §3.3, §3.7
- [P3] §3.6 — 教学要点要的五行表含「发送侧落点」，与 §4.1 的入口清单重复列同一批路径落点 — 最小修法：§3.6 表只留分组/架构/引导面三列，落点归 §4.1 — 依据: §4.1
- [P3] §3.8 — 重复 §3.2.1 的 UEFI 来源记录例外括注（分类器直写 wire source 分区、接收侧解码落 `.bss`、不经 `BootStorage`） — 最小修法：§3.8 改为「D-I3 的例外见 §3.2.1」 — 依据: §3.2
- [P3] §4.2 — Ch4 章首表已列出 UEFI 序列细节（`preflight_dtb`/`NeedBiggerBuffer` 重试、EBS、`cross_validate_config_dtb`/`assert_bootstrap_outside_memmap`），§4.2 九个动作又逐项列出 — 最小修法：章首表只留路径/入口/分组/详节，序列细节归 §4.2 — 依据: §Ch4 大纲（实现）
- [P3] §4.6 — §4.1 已展开 `resume_additive` 的四步内部顺序，§4.6 自称「只点名它在换手后的位置」却又重复四步 — 最小修法：§4.6 只写换手后的位置，内部顺序引用 §4.1 — 依据: §4.1

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 对照 §本质 / 大纲原则、§构件声明、code:§Ch1. 核心抽象、code:§Ch4. 衔接声明
- §本质 / 大纲原则 OK — 对照 code:§Ch1. 核心抽象、code:§Ch2. 四条不变量
- §构件声明 OK — 对照 §本质 / 大纲原则、code:§Ch3. 决策清单、fact:fact#F3
- §Ch3 大纲（设计决策） OK — 对照 code:§Ch3. 决策清单、code:§Ch2. 四条不变量
- §3.1 OK — 对照 code:§Ch3. 决策清单、fact:fact#F4
- §3.2 OK — 对照 code:§Ch2. 四条不变量、code:§Ch3. 决策清单
- §3.3 OK — 对照 code:§Ch2. 四条不变量、code:§Ch3. 决策清单、fact:fact#F5
- §3.4 OK — 对照 code:§Ch2. 四条不变量、code:§Ch3. 决策清单
- §3.5 OK — 对照 code:§Ch3. 决策清单
- §3.6 OK — 对照 code:§Ch3. 决策清单、fact:fact#F3
- §3.7 OK — 对照 code:§Ch2. 四条不变量、code:§Ch4. 衔接声明
- §3.8 OK — 对照 code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — 对照 code:§Ch4. 衔接声明、fact:fact#F1
- §4.1 OK — 对照 code:§Ch4. 衔接声明、fact:fact#F3
- §4.2 OK — 对照 code:§Ch4. 衔接声明、fact:fact#F4
- §4.3 OPEN — 依据: §3.5
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 code:§Ch4. 衔接声明
- §4.4 OK — 对照 code:§Ch1. 核心抽象、fact:fact#F1
- §4.5 OK — 对照 code:§Ch1. 核心抽象、code:§Ch4. 衔接声明
- §4.6 OK — 对照 code:§Ch3. 决策清单、code:§Ch4. 衔接声明
- §4.7 OK — 对照 fact:fact#F1、fact:fact#F2、fact:fact#F3、code:§Ch4. 衔接声明
- §4.8 OK — 对照 code:§Ch4. 衔接声明
- §4.9 OPEN — 依据: §4.7
- §审查 OK — 对照 §本质 / 大纲原则、§构件声明

## Probes
- 结构冗余: §4.3 与 §3.5 都把 UEFI/U-Boot 两种取件实现的差异讲一遍；同一张对照表归一处，读者少读一遍。

SUBAGENT WORK END
