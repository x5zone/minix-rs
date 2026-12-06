<!-- wf5 {"body_sha": "edbddb5e835c4e7915f86c5c934062ca542d49d1c8ed140af30479c8e8d29589", "commit": "d147902364a2d77616f8329aa61a4ec46603c9c6", "dispatch": "ses_wf501bootoutline02instru04f91bdc7f19", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch12/r02-fd17620a/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r02", "rules": "5c1fcd6749d0d48e", "unit": "outline-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "scope": "8b952b2943bec5fe46bfda7034f9fccd37fc87401c045dfd5b2ac3e1954e046b"}} -->
## Findings
- [P2] §2.3 — 清单项实际顺序仍为“`memcpy(&kinfo,...)`、`memcpy(&kmess,...)`、`sizeof` 断言、`boot_procs` 复制、I4 映射、`cstart` 边界”（I1,I1,I2,I2,I4,I3），与同段声称的“按 §2.1 的同一展开序（I4→I2→I3）排列，表头注明「按 kmain 代码出现顺序」”矛盾；`minix3/minix/kernel/main.c:kmain` 的实际顺序是 I1(复制)→I4(板号映射)→I2(assert/boot_procs)→I3(cstart)。最小修法：把 §2.3 清单重排为 `memcpy(&kinfo,...)`、`memcpy(&kmess,...)`、I4 映射、`sizeof` 断言、`boot_procs` 复制、`cstart` 边界，并保留“前两项为 §2.0 复制步骤、其后按 kmain 代码出现顺序 I4→I2→I3”的表头说明。 — 依据: §2.3, §2.1, fact:fact#F2
- [P2] §2.1 — §2.1 已说明 I4→I2→I3 的理由，但其“§2.3 的清单按同一序排列”与 §2.3 实际清单不符（§2.3 仍把 I2 列在 I4 前），跨节一致性声明未兑现。最小修法：在修正 §2.3 清单顺序后，保持 §2.1 该句不变即可；若暂不改 §2.3，则 §2.1 不得宣称“按同一序排列”。 — 依据: §2.1, §2.3, fact:fact#F2

## Verdicts
- §01-boot-shim-bootstrap — Ch1&&Ch2 大纲 OK — 依据: §01-boot-shim-bootstrap — Ch1&&Ch2 大纲, scope:scope#本篇主线, fact:fact#F1
- §本质 / 大纲原则 OK — 依据: §本质 / 大纲原则, scope:scope#本篇主线, scope:scope#边界补充
- §构件声明 OK — 依据: §构件声明, §1.0, §1.4, §2.0, §2.3（四项齐备：章首角色具体、小结指名“读者必须带走/不重述”、术语候选均给原因、失败对照位置一致指向 Ch3）
- §Ch1 大纲（理论） OK — 依据: §Ch1 大纲（理论）, scope:scope#本篇主线
- §1.0 OK — 依据: §1.0, scope:scope#边界补充, scope:scope#排除范围（三问+边界明确，可检查）
- §1.1 OK — 依据: §1.1, fact:fact#F1, scope:scope#ML-1（对象/产生-消费-窗口/失败形态分工到 §1.2 清楚）
- §1.2 OK — 依据: §1.2, fact:fact#F2, scope:scope#ML-2（I1-I4 各有判据与破坏形态，边界可检查）
- §1.3 OK — 依据: §1.3, fact:fact#F3, scope:scope#ML-3（三架构行存在且点明“实现各异、语义同一”；riscv64 明确标注示意；不越界到 Ch3/Rust 命名）
- §1.4 OK — 依据: §1.4, §1.1, §1.2, §1.3（自检表分组、回收点与缺项行可闭合检查）
- §Ch2 大纲（C 实现） OK — 依据: §Ch2 大纲（C 实现）, scope:scope#本篇主线
- §2.0 OK — 依据: §2.0, fact:fact#F1, scope:scope#边界补充（两次 memcpy 锚点、源/目标/长度与失败形态可教学检查）
- §2.1 OPEN — F-f69fd0760b52
- §2.2 OK — 依据: §2.2, fact:fact#F5, fact:fact#F1, scope:scope#排除范围（构造侧记账→I1 复制链路与字段投影表约束可执行）
- §2.3 OPEN — F-47781124fa58
- §审查 OK — 依据: §审查, prompt/review-rules/outline-review.md（三视角 3/3 与 INPUT-SHA256 冻结条件已写明）
- §Ch3（不在本篇） OK — 依据: §Ch3（不在本篇）, scope:scope#排除范围（失败对照归 Ch3，边界清楚）

## Probes
- 前置缺口: §2.2（`kinfo_t` 字段/构造或接收/对应判据/缺项后果` 表）要求“每行回指 I1/I2/I4”，但未给出最小示例行；写正文时作者可能把 `mbi`/`memmap`/`module_list` 混成一行而丢失逐字段缺项后果，建议在大纲表格约束后补一行示例格式。
- 结构判定: 检查过的最强结构风险是 §2.1/§2.3 的遍历序一致性（依赖边 §2.0→§2.1→§2.3，且 §2.3 回指 §2.1）。该风险当前未通过（见 F-f69fd0760b52、F-47781124fa58）；除该点外，I1–I4 定义在 §1.2 先于 Ch2 使用，Ch2 节序与对象/不变量依赖成立。

SUBAGENT WORK END
