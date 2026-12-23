<!-- wf5 {"body_sha": "bf1d485220678ea305f44ff9abc69f97329ca091f419ff245ace244c630e8628", "commit": "d82c7e8be28d37823e063aba955f979f3f1d8c4c", "dispatch": "ses_wf502highebodych601navigab8968390114f", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r01-d9e393fd/artifact/body-ch6-8eb36685.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r01-d9e393fd/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch6": "1507ddc678490ced0bde12abd68d210ba3e9575e0e158caddea4940c3819040c"}} -->
## Findings
- [P3] §6 — 首段把症状落点写成「建表、装载或换栈」，漏了链接时刻，而 §6.1 第 3 行与 §6.2 第一组正是链接期诊断。 — 改为「链接、装载、建表或换栈」，或直接说「四个时刻」。 — 依据: §6. 诊断, code:§Ch1. 核心抽象
- [P2] §6.0 — 括注定义了本章再未出现的 EBS，并把「启动链上下文」指到 §3.1（链接脚本形态，不是启动链；启动链在 §3.6–§3.8/§4.5）。 — 删掉该括注；若要保留 EBS，把指针改到真正讲启动链的小节。 — 依据: §6.0, outline-ch6:§Ch6 大纲（诊断）
- [P3] §6.1 — 表的「确认动作」列只给命令名，不指向 §6.2 命令组；从一行症状跳到约 50 行的围栏时没有路标（大纲要求该列指向 §6.2 组）。 — 每行末尾加「§6.2 第 N 组」，或表后补行号→组号对照。 — 依据: outline-ch6:§6.1, §6.2
- [P2] §6.2 — 同一命令围栏里 $ 提示符时有时无（第一至四组没有，第五组与失败现场围栏有），按 $ 拆条时条目边界不一致，整块复制会把 $ 当命令。 — 统一去掉 $（GDB 保留 (gdb)），或全部保留并注明 $ 不是命令的一部分。 — 依据: §6.2, outline-ch6:§6.2
- [P2] §6.2 — 失败现场段落放在 --- 之后且无标题，同文档 §3、§5 的失败现场都有标题，跳读时容易漏掉这段关键教学。 — 加标题 #### 典型失败模式：把高半取指失败直接归因于 AT()（留在 §6.2 内）。 — 依据: §6.2, outline-ch6:§6.2
- [P3] §6.2 — 「预期：…」一句与紧接着「五组命令的预期输出」五条重复同一批读数，读者读两遍。 — 删掉一句式预期，或改成「逐组读数见下」。 — 依据: §6.2
- [P2] §小结 — 小结是三条原则，不是 Ch6 结构判据要的「现象→小节路由表」，读者排查完想按现象回头找小节时没有入口。 — 保留三层顺序一条，另加 3–4 行现象→小节路由（如 低地址取指失败 → §6.1 第 1 行／§6.2 第四、五组）。 — 依据: §小结, outline-ch6:§构件声明

## Verdicts
- §6 OK — §6. 诊断, outline-ch6:§本质 / 大纲原则, code:§Ch1. 核心抽象
- §6.0 OPEN — 依据: §6.0, outline-ch6:§Ch6 大纲（诊断）
- §6.1 OK — outline-ch6:§6.1, §6.2
- §6.2 OPEN — 依据: §6.2, outline-ch6:§6.2
- §小结 OPEN — 依据: §小结, outline-ch6:§构件声明
- §术语 OK — §术语, outline-ch6:§构件声明

## Probes
- 跳读点: §6.2 第五组 GDB 会话之后可直接跳到「五组命令的预期输出」第五组核对 pc/sp，不必回读整段围栏。
- 回读: §6.1 第 1 行把三个故障时刻分别回指 §4.3、§4.4 与 §2.3/§2.4，需要按指针回读上一章。
- 结构判定: §6 → §6.0–§6.2 → §小结/§术语 的标题层可成图；§6.2 内部只有一个围栏和一段无标题的失败现场。

SUBAGENT WORK END
