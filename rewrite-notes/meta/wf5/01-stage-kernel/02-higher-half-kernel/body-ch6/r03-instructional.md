<!-- wf5 {"body_sha": "a95faa720cd5b2d9a1836d6c727a64d0ef7a5ab9cde75d99c1c533e6ab7064db", "commit": "c01df3970d56cde9e358ab4253ef910d017ac8cb", "dispatch": "ses_wf502highebodych603instruffc4e157c420", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r03-962a7e9c/artifact/body-ch6-0931a2de.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r03-962a7e9c/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r03", "rules": "96a31eba71f10e3f", "unit": "body-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch6": "1507ddc678490ced0bde12abd68d210ba3e9575e0e158caddea4940c3819040c"}} -->
## Findings
- [P2] §小结 — 小结只有「现象 → 小节路由表」，缺大纲小结契约承诺的「先静态布局、再动态异常、最后 GDB 读值」三层顺序（§6.0 又称「本章只有两层」，复核顺序也只写到「先静态、后动态」）。 — 在路由表前补一句三层顺序，并把第三层指到 §6.2 第五组。 — 依据: outline-ch6:§构件声明
- [P3] §6.2 — 第三组注释与第三条预期输出几乎逐字重复 L4 的「三架构语义同一、只是平移量常量不同」，同一知识读两遍。 — 保留注释里的完整说明，预期输出改成「平移量因架构而异，判据见第三组注释」。 — 依据: outline-ch6:§6.2
- [P3] §小结 — 末句与 §6.1 诊断注记重复解释 `kernel: arch_boot entered` 不属于阶段路标。 — 小结只留「串口进度读法见 §6.1 诊断注记」，删去重复解释。 — 依据: outline-ch6:§6.1
- [P3] §术语 — 大纲术语候选叫「正式路标」，正文术语表叫「阶段路标」，同一概念两个名字。 — 统一为一个名称并在另一处注明同义，或同步改大纲。 — 依据: outline-ch6:§构件声明

## Verdicts
- §6 OK — 对照 outline-ch6:§本质 / 大纲原则、§6.0、§6.1：首段给出诊断目标与分诊入口，符合 Ch6「按现象分诊」的角色。
- §6.0 OK — 对照 outline-ch6:§本质 / 大纲原则、§6：导读给出两层入口与基础清单；基础清单未列 GDB/readelf 只记在 Probes，不构成 finding。
- §6.1 OK — 对照 outline-ch6:§6.1、code:§Ch2. 四条不变量；分诊表三列齐全，三个故障时刻有区分段与诊断注记。
- §6.2 OK — 对照 outline-ch6:§6.2、code:§Ch3. 决策清单；五组命令各有目标、命令与预期读数，机械门通过；重复问题记 P3。
- §小结 OPEN — 依据: outline-ch6:§构件声明；见 Findings 的 [P2] 三层复核顺序缺失。
- §术语 OK — 对照 outline-ch6:§构件声明、§6.1：四条术语都在正文有落点；命名差异记 P3。

## Probes
- 未落地前置: §6.0「阅读本节前需要以下基础」未列 GDB/readelf 与链接脚本符号（AT()、_kern_offset、KERNEL_PHYS_BASE），而 §6.2 五组命令都依赖它们。
- 概念依赖: §6.1 依赖 §5.3 的阶段路标与 §4.4 的 riscv64 delta 反例；§6.2 第五组再依赖 §6.1 的故障地址读法，前后顺序成立。
- 工作记忆: §6.1 三列表格已把症状、怀疑对象、确认动作分列；§6.2 五组各有目标注释，组间边界清楚。
- 可删句: §小结末句与 §6.1 诊断注记重复。
- 回读: §6.2 第五组的 v1 send/receive 靠前章语境理解，本章不必展开。
- 结构判定: §6.2 第三组（L4 判据）与第五组（跳转/切栈的共同证据）都有一句「实现各异、语义同一」；§6.1 表里的三处 jump_to_kmain 只是锚点并列，不是机制对照段。
- 掌握物: 小结路由表与五组预期输出覆盖大纲两条「学会什么」；缺口是三层复核顺序（已记 P2）。
- 节序建议: 保持 §6.0 → §6.1 → §6.2 → §小结 → §术语 的现有节序，不需要重排。
- 机械门: ch6-repro-check --strict 退出码 0；禁用词 grep 无命中。

SUBAGENT WORK END
