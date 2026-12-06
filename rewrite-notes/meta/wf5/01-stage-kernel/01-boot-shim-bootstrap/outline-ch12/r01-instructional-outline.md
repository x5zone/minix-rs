<!-- wf5 {"body_sha": "83720fe341522658dd93ff4a864365542d7797fea45472d3750739b7ab46cf20", "commit": "cf70b957e0b1441a6e5d08aaf01afc2b3c305850", "dispatch": "ses_wf501bootoutline01instrud55948bfc4d3", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch12/r01-fdfea7b0/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r01", "rules": "5c1fcd6749d0d48e", "unit": "outline-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "scope": "8b952b2943bec5fe46bfda7034f9fccd37fc87401c045dfd5b2ac3e1954e046b"}} -->
## Findings
- [P2] §2.1 — `I4→I2→I3` 的展开顺序与 §1.2 的不变量定义顺序（I1–I4）及 §2.3 清单末尾“`cstart` 边界、I4 映射”的步骤顺序冲突，且未说明重排依据（按 kmain 代码出现顺序还是按教学分组）；读者在 Ch1 建立 I 编号后，Ch2 两处给出不同遍历序，回收 I4 位置时会断裂。 — 违反结构原则“节序/概念回收一致”。修法：统一 §2.1 与 §2.3 的遍历顺序；若按 kmain 实际代码顺序则在 §2.1 首句写明“以下按 kmain 代码出现顺序”，并让 §2.3 同序且保留 I 编号回指；若按概念分组重排则在 §2.1 给出与 §2.3 的显式映射。 — 依据: §1.2, §2.1, §2.3, fact:fact#F2
- [P2] §2.3 — 清单将 “I4 映射”列在 `cstart` 边界之后，而 §2.1 正文先讲 I4 再讲 I2/I3，同一组不变量在代码层索引中出现第二套顺序，工作记忆负荷上升且与 §2.1 无回指说明。 — 违反结构原则“节序一致/章末掌握物可回收”。修法：将 §2.3 清单顺序与 §2.1 统一，并在表头注明排序依据（代码出现顺序或 I 编号顺序）。 — 依据: §1.2, §2.1, §2.3, fact:fact#F2

## Verdicts
- §01-boot-shim-bootstrap — Ch1&&Ch2 大纲 OK — 对照 scope:scope#本篇主线, scope:scope#边界补充, §本质 / 大纲原则, §构件声明, §1.0, §2.0
- §本质 / 大纲原则 OK — 对照 scope:scope#本篇主线, fact:fact#F1, fact:fact#F2, fact:fact#F3, §1.2, §1.3
- §构件声明 OK — 对照 §本质 / 大纲原则, §1.4, §2.3, scope:scope#排除范围（Ch3 失败对照位置一致）
- §Ch1 大纲（理论） OK — 对照 scope:scope#本篇主线, §1.0, §1.1, §1.2, §1.3, §1.4
- §1.0 OK — 对照 scope:scope#排除范围, scope:scope#边界补充, §1.2, §2.1（三问开场、边界与 cstart/02 归属清楚）
- §1.1 OK — 对照 fact:fact#F1, scope:scope#纳入范围, §1.2（对象身份/窗口/产生消费边界可回收）
- §1.2 OK — 对照 fact:fact#F1, fact:fact#F2, scope:scope#本篇主线, §2.0, §2.1（I1–I4 判据与破坏形态完整，编号契约已声明）
- §1.3 OK — 对照 fact:fact#F3, fact:fact#F4, scope:scope#锚点补充, §1.2（三架构行存在且点明“实现各异、语义同一”；riscv64 标注示意且不展开）
- §1.4 OK — 对照 §1.1, §1.2, §1.3, scope:scope#本篇主线（自检表三层分组与三问回收点闭合）
- §Ch2 大纲（C 实现） OK — 对照 scope:scope#纳入范围, fact:fact#F1, fact:fact#F2, fact:fact#F5, §2.0, §2.1, §2.2, §2.3
- §2.0 OK — 对照 fact:fact#F1, §1.1, §1.2（两次 memcpy 的源/目标/长度与 I1 回扣明确，有失败形态）
- §2.1 OPEN — 依据: §1.2, §2.1, §2.3, fact:fact#F2
- §2.2 OK — 对照 fact:fact#F5, fact:fact#F1, fact:fact#F2, scope:scope#排除范围, §1.3, §2.0, §2.1（字段投影到 I1/I2/I4，I3 不列表，构造侧代表例与边界已声明）
- §2.3 OPEN — 依据: §1.2, §2.1, §2.3, fact:fact#F2
- §审查 OK — 对照 §本质 / 大纲原则, §构件声明, scope:scope#越界检查（声明三视角 3/3 与 INPUT-SHA256 冻结条件）
- §Ch3（不在本篇） OK — 对照 scope:scope#排除范围, §构件声明, §1.2（失败对照归 Ch3，边界清楚）

## Probes
- 前置缺口: §2.2（`kinfo_t` 字段表）要求同时承载 i386 构造侧记账时序与三路径共同接收投影，读者若未先稳住 §1.3 的“路径差异/接收同一”边界，容易把 i386 `add_memmap/cut_memmap` 误读为三路径共同构造步骤。
- 最强结构风险: §2.1/§2.3（I 编号遍历顺序）— 当前已能看出 I4 在 §2.1 前置、在 §2.3 后置的冲突；若不统一，Ch2 代码层回收会削弱 §1.2 建立的 I1–I4 心智模型，但该风险属于顺序一致性问题，不否定 I1–I4 判据本身已定义完整。

SUBAGENT WORK END
