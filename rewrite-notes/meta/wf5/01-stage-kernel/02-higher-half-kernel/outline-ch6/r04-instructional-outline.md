<!-- wf5 {"body_sha": "29c5fd62c329be47784180f1577e6980824815db415219aa20a3fa385c98c611", "commit": "b62faf5023ca8a8c701ef69043bfe8c28b8c916b", "dispatch": "ses_wf502higheoutline04instru0342f68a4a27", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch6/r04-38e7d65e/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r04", "rules": "96a31eba71f10e3f", "unit": "outline-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §6.1 的分诊表标称「症状（含故障时刻）」，但 ⑥ 栈回溯异常与 ⑦ 模块字节或名称错位两行没有故障时刻标签，七行无法沿同一列对照；违反分诊表「同一列同一判据」的组织原则 — 最小修法：给 ⑥ 补「进入 kmain 后」、⑦ 补「装载/进入 kmain 前」。依据: §6.1, §本质 / 大纲原则

## Verdicts
- §02-higher-half-kernel — Ch6 大纲 OK — §02-higher-half-kernel — Ch6 大纲, §本质 / 大纲原则, §构件声明, §Ch6 大纲（诊断）, §6.1, §6.2
- §本质 / 大纲原则 OK — §02-higher-half-kernel — Ch6 大纲, §Ch6 大纲（诊断）
- §构件声明 OK — §02-higher-half-kernel — Ch6 大纲, §本质 / 大纲原则
- §Ch6 大纲（诊断） OK — §6.1, §6.2
- §6.1 OK — §Ch6 大纲（诊断）, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明, fact:fact#F1, fact:fact#F3
- §6.2 OK — §Ch6 大纲（诊断）, code:§Ch4. 衔接声明, fact:fact#F1, fact:fact#F4

## Probes
- 前置缺口: §6.1 ①/②/⑥ 的跨章依赖（§4.4 的 riscv64 `delta`、§2.3/§2.4 的 C 侧对照、§5.3 的 `fp_zero`）都已在原处回指，本章没有未标注来源的前置概念。
- 最强结构风险: §6.2 一节承载五组命令、三架构读数与失败样式，工作记忆负荷最高；但每组都有可复算的预期值，教学要点又规定「先关键行读法、再回答哪一层」，分组边界清楚，故仍成立。
- 三架构判定: §6.2 的三架构读数把差异落在具体读数上，并点明「三层排查顺序语义同一、具体读数因架构而异」，符合「实现各异、语义同一」。
- 依赖边: §6.1 → §6.2（分诊三列指向命令组）与 §6.2 → §6.1（各组回答哪一层）两条依赖边成立，节序无倒置。
- 回读: §6.1 的七行与 §6.2 的五组一一可对上（①→第四/五组，②→第一/三组，③→第一组，④→第四/五组，⑤→第一/三组，⑥→第四/五组，⑦→01 篇 4.4）。

SUBAGENT WORK END
