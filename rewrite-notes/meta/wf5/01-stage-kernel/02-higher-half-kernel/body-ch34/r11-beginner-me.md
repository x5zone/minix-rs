<!-- wf5 {"body_sha": "da33decd0f8b4e8ca14ddf1b18f47d08c43efa36cd580673de6187c21da4eb61", "commit": "bd959db93e68a35cbf0155889b1fab18911f4c2d", "dispatch": "ses_wf502highebodych311beginnd16831851bbd", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r11-1a97ccc1/artifact/body-ch34-c731d59a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r11-1a97ccc1/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r11", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §3.4 — 「去掉 `AlreadyMapped` 守卫会怎样」里用了 `e3` 与 `i2`：`e3` 没有说成 PDPT 条目，`i2` 则完全没有定义（只有 `pd` 有括注），初学者对不上 `pd + i2*8` 的来历。 — 补一句「`e3` 是 PDPT 条目，`i2` 是该 2 MiB 块在 PD 内的下标」，或改用文字描述偏移。 — 依据: §3.4
- [P3] §4.5 — 收尾句「下一篇从 `kmain` 的第一条指令开始，先把保护结构装上」与同节状态表「`kmain` 的早期阶段……只做校验与信息收存，不安装保护结构」互相矛盾，读者不知道 `kmain` 开头到底先做什么。 — 改为「下一篇从 `kmain` 的第一条指令开始：先校验与收存启动信息，再由 `init_protection` 装上保护结构」。 — 依据: §4.5
- [P3] §4.5 — 4.5.1 说「直核家族（`arch_boot` 三个 cfg 分支）」，把 x86_64 的 `arch_boot` 分支也算进直核家族，而同节末又说「x86_64 没有直核面」。 — 改为「走 `arch_boot` 的家族（含 x86_64/aarch64 内联测试载体）」，或只写「`arch_boot` 的三个 cfg 分支收敛在 `arch_boot_finish`」。 — 依据: §4.5

## Verdicts
- §3 OK — 对照 §3.0、outline-ch34:§本质 / 大纲原则
- §3.0 OK — 对照 code:§Ch1. 核心抽象、outline-ch34:§构件声明、§4.5
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F1
- §3.2 OK — 对照 outline-ch34:§3.2、fact:fact#F4
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch3. 决策清单
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch2. 四条不变量
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch2. 四条不变量
- §3.6 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.7 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch4. 衔接声明
- §3.8 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、§3.6
- §失败现场： OK — 对照 outline-ch34:§构件声明、§3.1
- §小结 OK — 对照 outline-ch34:§Ch3 大纲（Rust 设计决策）、§3.4
- §术语 OK — 对照 §3.0、outline-ch34:§构件声明
- §4 OK — 对照 §4.0、outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — 对照 §4.1、§4.3、§4.5
- §4.1 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F1
- §4.2 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4
- §4.3 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量
- §4.4 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch4. 衔接声明
- §4.5 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、§4.4
- §4.6 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F3
- §小结 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、§4.5
- §术语 OK — 对照 §4.0、code:§Ch4. 衔接声明

## Probes
- 未读懂处: §4.3「缓存属性」条 — `RSDP`、`MADT`、`ACPI 链` 只出现名字，没有一句说明它们是什么表、由谁生产。
- 未读懂处: §4.3 Step 2c 段 — `ACLINT SSWI` 只有「定时器/软件中断设备」的括注，它与 PLIC 的分工、为什么 `bootstrap = false` 没有交代。
- 未读懂处: §3.2 字段偏移表 — `e_phoff / e_phentsize / e_phnum` 同格写「32 / 54 / 56」，要对位才知道哪个数对应哪个字段。

SUBAGENT WORK END
