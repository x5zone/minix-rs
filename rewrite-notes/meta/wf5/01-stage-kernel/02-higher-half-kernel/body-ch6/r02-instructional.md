<!-- wf5 {"body_sha": "7a1a8e11fae3599396ae0cf5bad7d0021ce2efe3a270319851574f798392dd99", "commit": "3f9746171292a05092cc831771189ea550d7bf7e", "dispatch": "ses_wf502highebodych602instru156b921fc1f7", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r02-fdbe3bff/artifact/body-ch6-0931a2de.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r02-fdbe3bff/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "body-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch6": "1507ddc678490ced0bde12abd68d210ba3e9575e0e158caddea4940c3819040c"}} -->
## Findings
- [P3] §小结 — 路由表第 1 行把 §6.1 第 1/2 行合并导向第四/五组，但 §6.1 第 2 行的确认动作是第一/三组；路由表第 3 行又把 §6.1 第 5 行导向仅第五组，漏掉其确认动作里的第四组异常日志。 — 按各行确认动作拆箭头：第 1 行→第四/五组；第 2 行→第一/三组；第 4 行→第五组；第 5 行→第四组（故障地址）+ 第五组（SP）。 — 依据: §6.1, §6.2
- [P3] §术语 — 「恒等映射移除」释作「切地址空间后低半映射消失」，与 §6.1 把「恒等映射被移除时」和「首次切地址空间后」并列成两个要区分的时刻相冲突，读者会混成一个。 — 改为按可观察事件定义：「低半恒等映射被拆除后，仍在低半取指的代码会立刻失败」。 — 依据: §6.1

## Verdicts
- §6 OK — 对照 §6.0、§6.1、§6.2 与 outline-ch6:§Ch6 大纲（诊断）：章首段陈述诊断目标，6.0→6.1→6.2→小结→术语 的章序与「症状→命令→路由」的读者任务一致，无阻断项。
- §6.0 OK — 对照 §6 与 outline-ch6:§6.1：导读交代两层结构与前置基础，无阻断项。
- §6.1 RESOLVED — F-cdcec29a4c84 — "三个故障时刻按「故障地址 + 日志位置」区分"
- §6.2 RESOLVED — F-e4bbeb1d7520 — "L4 的判据三架构语义同一（所有 PT_LOAD 的 vaddr-paddr 平移量一致）"
- §小结 OK — 对照 §6.1 的 8 行症状表与 §6.2 的五组命令：路由表覆盖全部症状，无阻断项；指路偏差见 Findings 的 [P3]。
- §术语 OK — 对照 §6.1 的三时刻说明与 §6.2 的 L4/SP 读数：四条术语都有正文落点，无阻断项；释义精度见 Findings 的 [P3]。

## Probes
- 新概念: 分诊表三列 → 三个故障时刻（故障地址 + 日志位置）→ 五组命令（静态布局 → 动态异常 → GDB 读值）→ L4 语义同一而平移量随架构。
- 依赖图: §6.1 第 1 行依赖表后的三时刻说明与 §6.2 第四/五组；§6.2 第五组依赖第三组 L4 常量、§4.4 的 delta 与载体的 BootReport。
- 未落地前置: §6.2 第五组 — 「v1 send/receive」「直核」「BootReport」是读 PC 读数的前置，§6.0 的前置基础未登记它们，也未给回指。
- 掌握物: 能用 §小结 的路由表把 8 条症状分到 §6.2 五组，并解释 L4 的 PASS 行与退出码 0/1/2。
- 工作记忆负荷: 第五组一条长段同时持有 PC/SP、delta、L4 常量与 0x200000 差值；第三组的 L4 常量与第五组的差值解释已先行铺垫。
- 结构判定: 6.0 → 6.1 → 6.2 → 小结 → 术语 符合「先分诊、再命令、后路由」的读者任务，无节序调整建议。
- 幽灵概念: 无；§术语 四条都在 §6.1/§6.2 出现过。

SUBAGENT WORK END
