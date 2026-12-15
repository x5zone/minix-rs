<!-- wf5 {"body_sha": "c7a239570496f0f4c1bb0ec0c54b6045813aeb6e2f6866ad2e295412302ff973", "commit": "f4ad0d128d608aba43f473285c541eff877737b6", "dispatch": "ses_wf501bootoutline32reader5681107a8a4c", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r32-2a723902/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r32", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P3] §4.1 — 教学要点写「U-Boot 动作清单见本节表对应行」，但 §4.1 里没有表，U-Boot 行在本章开头的五路径表中 — 把「本节表」改成「章首表」，或直接指向 §4.2 的九动作表 — 依据: code:§Ch4. 衔接声明
- [P3] §4.6 — 讲什么写「四个运行期字段及偏移见本节表与 `handoff_v1.rs` 的 `envelope_offsets`」，但 §4.6 没有表，偏移只能从 `envelope_offsets` 取得 — 删去「本节表与」只留 `envelope_offsets`，或在本节大纲里把该表列出来 — 依据: code:§Ch2. 四条不变量

## Verdicts

- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 两章范围与主线一致，无章级越界；对照 fact:pre
- §本质 / 大纲原则 OK — 主线与类型边界一致；对照 code:§Ch1. 核心抽象
- §构件声明 OK — 两章各一行四列，术语候选均给理由，失败对照只在 Ch3；对照 code:§Ch3. 决策清单、code:§Ch4. 衔接声明
- §Ch3 大纲（设计决策） OK — 决策与不变量都有落点；对照 code:§Ch3. 决策清单、code:§Ch2. 四条不变量
- §3.1 OK — 语义边界与 C 侧事实分开；对照 code:§Ch1. 核心抽象、fact:fact#F4
- §3.2 OK — 类型分工、字段台账与参数分歧都落到决策；对照 code:§Ch3. 决策清单、fact:fact#F1
- §3.3 OK — 双表、来源记录与 RAM 权威对齐；对照 code:§Ch2. 四条不变量、fact:fact#F5
- §3.4 OK — 换手按 D-I3 讲成所有权问题；对照 code:§Ch2. 四条不变量
- §3.5 OK — FileBytes 与 Cow 的取舍对应 P-6-A；对照 code:§Ch3. 决策清单
- §3.6 OK — 3+2 分组与「实现各异、语义同一」齐备；对照 code:§Ch3. 决策清单、fact:fact#F3
- §3.7 OK — 五处门链覆盖 D-I4 各段；对照 code:§Ch2. 四条不变量
- §3.8 OK — 四类反例对位 D-I1–D-I4 并回收门链；对照 code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — 五条路径与接收侧按设计展开；对照 code:§Ch4. 衔接声明
- §4.1 OK — 入口、两条接收链与 U-Boot 准备段齐全（P3 见 Findings）；对照 code:§Ch4. 衔接声明
- §4.2 OK — UEFI 九动作含分类、EBS 与 EBS 后两项校验；对照 code:§Ch4. 衔接声明
- §4.3 OK — P-9 裁剪、空模块 fail-fast 与测试钉住都在；对照 code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 几何放行/halt 臂与三条可合成负例按设计登记；对照 code:§Ch4. 衔接声明
- §4.4 OK — 两条接收路径都汇到 land_and_store；对照 code:§Ch2. 四条不变量、code:§Ch4. 衔接声明
- §4.5 OK — 六个落地区与容量不足 fail-closed 对应 D-I3；对照 code:§Ch2. 四条不变量
- §4.6 OK — 运行期字段续接与 P-1 固定偏移一致（P3 见 Findings）；对照 code:§Ch2. 四条不变量、code:§Ch3. 决策清单
- §4.7 OK — C 接收点与 01/02/03 分工准确；对照 fact:fact#F1、fact:fact#F2、fact:fact#F3
- §4.8 OK — DM 只作概念入口，建立归 02；对照 code:§Ch4. 衔接声明
- §4.9 OK — 只收边界与归属，不重开机制；对照 code:§Ch4. 衔接声明
- §审查 OK — 三视角 3/3 与自检项与本章一致；对照 code:§Ch4. 衔接声明

## Probes

- 盲重建: Ch3 先定类型与 D-I1–D-I4，再字段台账/参数规约、双表与权威、换手、取件、3+2 路径、门链、失败对照；Ch4 从入口链铺开，再 UEFI/U-Boot/直核取件与准备、接收构造、落地区、arena、C 对照、DM 概念、边界。
- 依赖边: §3.3 → §3.7（权威先于门链）；§3.4 → §4.6（换手理由先于代码形态）；§3.6 → §4.1（路径分组先于入口清单）。
- 节序对比: 实际节序与重建一致；§3.4 与 §3.5/§3.6 相互独立，先后不产生分叉后果。
- 读者问句-Ch3: §3.1 的 BootReport/BootHandoffV1 细节到 §3.2.1；§3.2.1 的 authority_has_source_record 到 §3.7；§3.3 的五条路径到 §3.6；§3.7 的失败形态到 §3.8。均有指路句。
- 读者问句-Ch4: §4.1 的 resume_additive 细节到 §4.4/§4.6/§4.8；§4.2 的模块裁剪到 §4.3、store 到 §4.5；§4.4 的六个 store 到 §4.5；§4.6 的门序回 §3.7。均有指路句，不构成 H1。
- 越界: 未发现章级越界或漏项；§4.3A 的覆盖表是验证手段而非不变量失败对照，§4.8 的 DM 只作概念入口。两处设计细节（§4.3 未点名 VMA≠LMA 夹具、§4.6 未列 wire 分区上限）作为 design-critic 输入，不按本节结构 finding 计。
- 未读懂处: §4.1 的 MNXBOOT1 表格式与 §3.6 的 FW_PAYLOAD 标签在本大纲内没有定义，可能在前两章，不在本轮材料里。
- 可删句: §4.3A 首段关于「失败覆盖/验证覆盖」的规则辩解可压成一句，但保留也不影响读者。
- 盲重建分歧: 无（重建结构与实际节序一致）。
- 结构判定: 最强结构风险是 §4.3A 的 halt 覆盖表与构件声明「Ch4 失败对照=无」的表面冲突；仍成立因为该表按分支列验证手段，设计 Ch4 衔接声明明确要求，且失败形态回指 §3.8 的不变量反例。

SUBAGENT WORK END
