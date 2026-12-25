<!-- wf5 {"body_sha": "fa3e40b69bbe8a72ccd30b72d0302ec08a5778d28108c8131d4aa88e669a0fed", "commit": "9b3f22f1c1a7a728dba072552f2b70b2fef8ce10", "dispatch": "ses_wf502highebodych604beginn46422585e14d", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r04-f3866a20/artifact/body-ch6-32c03c1d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r04-f3866a20/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r04", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch6", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "outline-ch6": "5dcea0f94223e2c2c915158db19c5ffa0d376d4f43255c5d9fdee1dda05282ab"}} -->
## Findings
- [P3] §6.1 — 第 4 行引号中的“只跳不切”在 §2.4 原文不存在，读者按引号去 §2.4 找不到这一说法。 — 去掉引号并改为“§2.4 的换栈与跳转必须成对”，或直接引用 §2.4 原句。 — 依据: outline-ch6:§6.1
- [P3] §6.2 — 第一组注释把 `.eh_frame_hdr` 写成三架构 LOAD 行共有的段内容，并把 `NOBITS` 写成 LOAD 行 `.bss` 的属性；当前 riscv64 工件的第二段只有 `.rodata`（无 `.eh_frame_hdr`），且 `NOBITS` 是 `.bss` 节的属性而非 `readelf -lW` 的 LOAD 行属性。 — 将 `.eh_frame_hdr` 限定为 x86_64/aarch64 当前工件（或改为“可能随 `.rodata` 落段”），并把 `.bss` 括注改为“RW，FileSiz 0，对应 NOBITS 节”。 — 依据: outline-ch6:§6.2
- [P3] §6.2 — 第四组汇总句称 `check_exception` 行同时给出故障类型与地址，与本节第 64 行“check_exception 行给向量（出错类型）、故障地址在紧随其后的异常明细行”相矛盾。 — 改为与第 64 行一致：`check_exception` 行只给故障类型（向量），故障地址看下一行（x86 看 CR2）。 — 依据: outline-ch6:§6.2

## Verdicts
- §6 OK — 对照 outline-ch6:§Ch6 大纲（诊断）、outline-ch6:§本质 / 大纲原则
- §6.0 OK — 对照 outline-ch6:§本质 / 大纲原则、outline-ch6:§构件声明
- §6.1 OK — 对照 outline-ch6:§6.1、code:§Ch2. 四条不变量
- §6.2 OK — 对照 outline-ch6:§6.2、code:§Ch3. 决策清单
- §小结 OK — 对照 outline-ch6:§构件声明、outline-ch6:§Ch6 大纲（诊断）
- §术语 OK — 对照 outline-ch6:§构件声明、code:§Ch4. 衔接声明

## Probes
- 未读懂处: §6.1 第 4 行「低侧别名」在本章没有定义或指路，冷读者不知道它指恒等窗口里的哪份映射。
- 回读: §6.2 第 77–80 行与第 97 行的 delta 算式需要回看 §4.4 的直核通路说明。
- 结构判定: 本章有 §6.0 导读、§6.1 分诊表、§6.2 命令、§小结路由表与 §术语，结构完整。

SUBAGENT WORK END
