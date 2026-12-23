<!-- wf5 {"body_sha": "4f1bb1ba769dca52c2c16c948ef4f9fb801e1f7afd5feee17e09fe8865e14e17", "commit": "d82c7e8be28d37823e063aba955f979f3f1d8c4c", "dispatch": "ses_wf502highebodych601instruae0e9491574a", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r01-d9e393fd/artifact/body-ch6-8eb36685.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r01-d9e393fd/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch6": "1507ddc678490ced0bde12abd68d210ba3e9575e0e158caddea4940c3819040c"}} -->
## Findings
- [P3] §6.0 — EBS 括注（`ExitBootServices`）在本章正文没有落点，全章只出现这一次，读者白背一个缩写 — 删掉括注，或在会看到 EBS 的那条日志读法处再说 — 依据: §6.0, §6.1
- [P2] §6.1 — 三个故障时刻只在首行括注里列名并回指四章，真正的区分判据（故障地址高低 + 日志位置）到小结第二条才出现，按表分诊时用不上 — 在表前加「时刻标签：判据」三行，首行只留标签与一处回指 — 依据: outline-ch6:§6.1, outline-ch6:§本质 / 大纲原则
- [P3] §6.1 — 「现行源码没有自标 `temporary` 的启动打印」是负向过程事实，读者没有对照对象 — 删掉这半句，只留 `arch_boot entered` 是入口标记、按阶段路标读进度 — 依据: §6.1
- [P1] §6.2 — L4 的三架构读数只并列数值并强调「不要拿 x86 的读数套另外两个架构」，没有一句点明三架构断言语义同一（都是 PT_LOAD 的 vaddr−paddr 平移量一致） — 补一句「三架构 L4 断言相同，只是平移量数值不同」再列三个数 — 依据: outline-ch6:§本质 / 大纲原则
- [P2] §6.2 — 第五组的 PC/SP 读数在围栏注释、`预期：` 汇总句与第五条（746 字符）三处重述，同一知识让读者付三次钱 — 围栏保留一处详解，汇总句与第五条改成指针，第五条按架构拆行 — 依据: §6.2, outline-ch6:§6.2
- [P2] §6.2 — 同一围栏里 readelf/grep 裸命令、qemu/gdb 带 `$`，且 `-S` 的 qemu 会挂住、gdb 要另开终端，命令状态没有交代 — 统一 `$` 口径并按条标「终端/是否阻塞/工作目录」 — 依据: §6.2, outline-ch6:§6.2
- [P3] §6.2 — 「失败现场如下：」是横线后一块无标题文本，夹在 §6.2 与小结之间，读者分不清它属于哪节，也没有按 TR-4 叫「典型失败模式」 — 给它「典型失败模式」小标题并归入 §6.2 末尾，或收成两句注记 — 依据: §6.2
- [P3] §6.2 — 「x86_64 的 .lrodata.* 已在 R4 收进 .rodata」带过程编号 `R4`，读者不知道 R4 指什么 — 改成「x86_64 的 .lrodata.* 已并入 .rodata」 — 依据: §6.2
- [P2] §小结 — 三条是原则复述，不是「现象→小节路由表」，读者拿着症状仍不知道该翻 §6.1 哪一行、§6.2 哪一组 — 改成 3–5 行路由表（症状 → §6.1 行 → §6.2 组/§5.3 阶段路标） — 依据: §小结, outline-ch6:§构件声明

## Verdicts
- §6 OK — 依据: §6
- §6.0 OK — 依据: §6.0, §6.1
- §6.1 OPEN — 依据: outline-ch6:§6.1
- §6.2 OPEN — 依据: outline-ch6:§6.2
- §小结 OPEN — 依据: outline-ch6:§构件声明
- §术语 OK — 依据: §术语, outline-ch6:§构件声明

## Probes
- 未落地前置: §6.2 第五组依赖 §4.4 的三条进入通路（v1 send/receive、direct-core、riscv64 direct leg）与 delta 的定义，§6.0 的前置清单只提四个时刻与 J1–J4，没提这一页，第一次读第五条预期要回翻。
- 概念依赖: 章首→§6.0 前置→§6.1 分诊→§6.2 命令→失败现场→小结/术语，无环；唯一悬空缩写是 EBS（已记 P3）。
- 结构判定: §6.0/§6.1/§6.2/小结/术语的顺序合理；失败现场无编号，建议归位（已记 P3）。
- 可删句: 第五条与汇总句的重复读数；诊断注记里 `temporary` 半句。
- 回读: §6.1 首行表格单元格（418 字符）与 §6.2 第五条（746 字符）各读两遍以上才通。

SUBAGENT WORK END
