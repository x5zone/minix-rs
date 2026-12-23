<!-- wf5 {"body_sha": "110bbf98477768410bdaed1236eef0af9709756999487e16eb0ffd2bec211c13", "commit": "af0ba328d69a3a847e491b07c2f65fe956f80ce3", "dispatch": "ses_wf502higheoutline02reader563e28c23991", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch6/r02-b707ef33/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "outline-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §6.2 — 第二组把两条常量计算接在「对三份链接脚本」之后，但 `0xF0400000`/`0x00400000` 是 C i386 的 `_kern_vir_base`/`_kern_phys_base`（`961` 是 PDE 下标，`0xf0000000` 是 `_kern_offset`），不是 `os/kernel-image/*.ld` 的基址，读者会把 C 的平移量当成 Rust 镜像的 L4 平移量。最小修法：点名这两个常量的来源与含义，或改为读取三份 `.ld` 的 `KERNEL_*_BASE` 再算。依据: §02-higher-half-kernel — Ch6 大纲, fact:fact#F1
- [P2] §6.2 — 第五组写「`nm` 值为 `0x80200144`」却没写是哪个符号，`nm` 输出有很多行，读者无法确认读的是 `la t1, {kmain}` 的目标。最小修法：点名该符号，并给出 `nm <工件> | grep kmain` 一类的读法。依据: §02-higher-half-kernel — Ch6 大纲, code:§Ch3. 决策清单
- [P2] §6.2 — 第三组把四选一参数写成 `x86_64|aarch64|riscv64|all`，照抄会被 shell 当成管道；脚本自己的用法是 `[x86_64|aarch64|riscv64|all]`。最小修法：加方括号或尖括号占位，或直接给一条具体调用。依据: §02-higher-half-kernel — Ch6 大纲, code:§Ch4. 衔接声明
- [P3] §6.1 — 同一对象有两套名字：构件声明里的「正式路标」在诊断注记里叫「阶段路标」，教学要点又把「恒等映射被移除时」写成「映射切换后」。最小修法：各留一个名字，并与讲什么/学会什么对齐。依据: §构件声明, §6.1

## Verdicts
- §02-higher-half-kernel — Ch6 大纲 OK — 依据: §本质 / 大纲原则, §构件声明, §Ch6 大纲（诊断）
- §本质 / 大纲原则 OK — 依据: §02-higher-half-kernel — Ch6 大纲, §Ch6 大纲（诊断）
- §构件声明 OK — 依据: §02-higher-half-kernel — Ch6 大纲, §本质 / 大纲原则
- §Ch6 大纲（诊断） OK — 依据: §6.1, §6.2
- §6.1 OK — 依据: §Ch6 大纲（诊断）, §本质 / 大纲原则
- §6.2 OPEN — 依据: §Ch6 大纲（诊断）, §本质 / 大纲原则

## Probes
- 盲重建: 只给「全篇本质 + 章知识点清单」，我重建的节序是「分诊表（症状 → 故障时刻/层 → 可证伪命令）→ 五组命令 → 失败现场」；实际 §6.1/§6.2 与此同构。
- 盲重建分歧: 无（Ch6.1/Ch6.2）；§6.1 对 §6.2 的组号前指是显式指路，不算分叉。
- 依赖边: Ch6.2 依赖 Ch6.1（记作 Ch6.2 → Ch6.1：§6.2 的失败现场与命令读法依赖 §6.1 的三层排除顺序与分诊框架），实际节序满足；反向 Ch6.1 → Ch6.2 只是组号指针，不构成理解依赖。
- 大纲读者问句 §6.1: 读到这里我以为已经知道第四/五组命令长什么样，但具体命令要到 §6.2 才给（组号已指路）。
- 大纲读者问句 §6.2: 读到这里我以为已经知道为什么先静态后动态，但理由在 §6.1 的本质与教学要点。
- 大纲越界: 未发现越界；对 §4.3/§4.4/§2.3/§2.4/§5.3 与 01 篇 4.4 都是指路，未复制其他章内容。
- 可删句: 无。
- 未读懂处: 无。

SUBAGENT WORK END
