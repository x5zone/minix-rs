<!-- wf5 {"body_sha": "75331c99e3d845c1b954e5f2c9200ec5cab3637e250af671c95666ea42e2e77c", "commit": "dda0f431c6ed646576d04f947aeea2a97e06722d", "dispatch": "ses_wf502higheoutline08reader9b71d06ff5ab", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch6/r08-8da1a681/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r08", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch6", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §6.1 — 确认命令指路与 §6.2 内容有两处错位：② 的「高半映射范围不足」只列 L3b/L5 而漏掉核对跨距的 L9；⑤ 说「第一/三组的跨距与 L5/L9」，但第一组只查 `Type: EXEC`、入口地址与 VMA/LMA 差，不查跨距。 — ② 的检查清单补 L9（可加 L4）；⑤ 把「跨距」改记到第三组 L5/L9，或注明跨距由第一组 `readelf -lW` 的 LOAD 行算出。 — 依据: §6.1, §6.2, §本质 / 大纲原则

## Verdicts
- §02-higher-half-kernel — Ch6 大纲 OK — 依据: §本质 / 大纲原则, §构件声明, §Ch6 大纲（诊断）, §6.1, §6.2
- §本质 / 大纲原则 OK — 依据: §02-higher-half-kernel — Ch6 大纲, §构件声明, §6.1, §6.2
- §构件声明 OK — 依据: §本质 / 大纲原则, §Ch6 大纲（诊断）
- §Ch6 大纲（诊断） OK — 依据: §本质 / 大纲原则, §6.1, §6.2
- §6.1 OK — 依据: §02-higher-half-kernel — Ch6 大纲, §6.2, §本质 / 大纲原则
- §6.2 OK — 依据: §02-higher-half-kernel — Ch6 大纲, §6.1, §本质 / 大纲原则

## Probes
- 盲重建: 以「全篇本质 + 章知识点清单」重建为两节：先按症状与故障时刻给出「怀疑对象 → 确认动作」的分诊表，再给五组可复制命令与预期读数（目标 ELF 布局、链接脚本常量、check-layout、QEMU 异常日志、GDB 读值），三层顺序「静态布局 → 动态异常 → GDB 读值」贯穿。
- 我重建的结构: Ch6.1 分诊表（症状/故障时刻 → 怀疑对象 → 指向命令组） → Ch6.2 五组可复制命令（目标工件、命令、预期读数、失败现场）。实际检验的依赖边是 Ch6.1 → Ch6.2：6.1 的「确认动作」列指向 6.2 的命令组，6.2 为 6.1 的假设给出可证伪的读数。
- 与实际节序的对比: 实际节序 6.1 → 6.2 与重建一致，无位置分叉；若把 6.2 提到 6.1 前，五组命令会缺少症状索引；若拆散两节，读者要在分诊与命令间反复回跳，分叉后果是诊断路径断裂。
- 大纲读者问句: 读 §6.1 ① 时三类故障时刻已有前章 §4.3/§4.4、§2.3/§2.4 的概念基础；读 §6.1 ②/⑤ 时 L3b/L5/L9 等断言编号已有前章清单（design 的 Ch4 载明 L0–L10 权威清单在 02）；§6.1 指向 §6.2 组号是索引式指路，未发现「先用后给」的概念依赖。
- 本章越界 / 大纲越界: 未发现越界：§6.1/§6.2 只引用既有脚本、断言与 QEMU/GDB 操作，未引入新实现机制；本质行点明三架构「三层排查顺序语义同一、具体读数因架构而异」；五字段与构件声明齐全，未发现契约要求而大纲漏项的内容。
- 盲重建分歧: 无实质分歧；重建的两节顺序与依赖边 Ch6.1 → Ch6.2 与实际节序一致。
- 最强结构风险: §6.1 的确认动作指向 §6.2 尚未展开的组号（索引到细节的前向引用），但 §6.1 的「学会什么」只要求选出怀疑对象与下一条确认命令，判据概念均来自前章，§6.2 逐组补齐工件、命令与读数，故不构成依赖倒置，结构成立。

SUBAGENT WORK END
