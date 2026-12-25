<!-- wf5 {"body_sha": "ae9c35131441b4d7d9f013a050aca723a6efed30960924eba597f45d9a2e6f37", "commit": "584548183c9ca9a0ed88d4914d83c5de804df32f", "dispatch": "ses_wf502highebodych605beginn15dc51511674", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r05-84644a05/artifact/body-ch6-32c03c1d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r05-84644a05/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r05", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch6", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "outline-ch6": "5dcea0f94223e2c2c915158db19c5ffa0d376d4f43255c5d9fdee1dda05282ab"}} -->
## Findings
- [P3] §6.1 — 第 3 行把 LMA 重叠的成因写成「`AT()` 用了常量表达式」，但 §2.1 的反例是 `AT(_kern_phys_base)` 这种与段 VMA 脱钩的固定物理基址，按段计算的 `AT(ADDR(sec) - _kern_offset)` 同样是链接期常量表达式 — 最小修法：把该格改为「`AT()` 用固定物理基址（如 `AT(_kern_phys_base)`）而非按段 VMA 计算」 — 依据: §6.1, outline-ch6:§6.1
- [P3] §6.1 — 第 6 行确认动作「三个量（`kern_virt_base`/`kern_phys_base`/`kern_size`）自己比对」没有说明与什么比对，冷读者不知道取哪一份值 — 最小修法：写明与链接脚本的 `KERNEL_VIRT_BASE`/`KERNEL_PHYS_BASE` 及 `bootface_common::KERN_SIZE` 对照 — 依据: §6.1, outline-ch6:§6.1
- [P3] §6.2 — 第四组预期说「源码只在失败分支打印对应 FAIL 行，没有 `INFO` 输出行」，但 `kmain_verify` 在 PASS/FAIL 前无条件打印 `SP`/`PC`/`FP`/`kern_virt_base` 读数行（只是没有 `INFO:` 标签），读者会误以为串口只有判定行 — 最小修法：改为「FAIL 行只在失败分支打印；SP/PC/FP 与 kern_virt_base 读数行在两种分支都会先打印」 — 依据: §6.2, outline-ch6:§6.2

## Verdicts
- §6 OK — 对照 §6, §6.0 与 outline-ch6:§02-higher-half-kernel
- §6.0 OK — 对照 §6.0, §6 与 outline-ch6:§本质 / 大纲原则
- §6.1 OK — 对照 §6.1 与 outline-ch6:§6.1（仅有 P3 记录级问题）
- §6.2 OK — 对照 §6.2, outline-ch6:§6.2 与 code:§Ch2. 四条不变量（仅有 P3 记录级问题）
- §小结 OK — 对照 §小结 与 outline-ch6:§构件声明
- §术语 OK — 对照 §术语 与 outline-ch6:§构件声明

## Probes
- 未读懂处: §6.1 第 7 行「`push 0` 的终止槽不在链上」在分诊表里没有上下文，初读易误以为该槽应参与帧指针回溯链。
- 回读: §6.2 第一组的 sed 命令需对照 readelf -lW 的「Section to Segment mapping」表头才能理解逐段对名。
- 结构判定: 章首段、§6.1 分诊表、§6.2 五组命令、§小结路由表与 §术语均在位，主线「症状→可疑落点→可证伪命令」走得通。

SUBAGENT WORK END
