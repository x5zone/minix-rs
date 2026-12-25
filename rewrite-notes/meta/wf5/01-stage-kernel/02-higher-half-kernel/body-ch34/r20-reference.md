<!-- wf5 {"body_sha": "8678d8e1f19a64bfb3a5c690b7bf500471222ec5fc8cb97fdcc836453cd1eb78", "commit": "9f6de40c0e22b4cb57b4bedc7326f0de4c0cd192", "dispatch": "ses_wf502highebodych320referec4a5968d95d6", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r20-d6d35596/artifact/body-ch34-d062103a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r20-d6d35596/reference.prompt.md": 1.0}, "role": "reference", "round": "r20", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch34", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "d51b44baf4ec4d7d20b22545bdbe77a6f05cf17ca57b76d077483786ea03000b"}} -->
## Findings
- [P2] §3.6 — 大纲 M-10 的学会目标要求说明为何必须用单一 `resume` 入口（单一 `init` 会断跨镜像游标），正文只给结论「分配器换手用单一 `resume(base, next, end)`，跨镜像续游标、不重发页」，没有交代单一 `init` 的失败形态 — 在 §3.6 该句补一句「单一 `init` 会在跨镜像续接时重置分配游标、重发已经发过的页」 — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- [P3] §4.5 — §4.5.1 表注「每条通路的计数与协议段换算以 01 篇的 3.6 节为唯一权威，本节不另立计数」与紧随其后的段落「通路的计数与换算以 01 篇 §3.6 为唯一权威，本节不另立计数」几乎逐字重复，参考读者在两处读到同一限定 — 删去其中一处，只保留一次 — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照
- [P3] §3.2 — 「进程内的 `KernelInfo`/`MemoryRegion`/`BootModule` 也不再声称 `repr(C)`」用「不再」指涉读者没见过的旧说法，属过程痕迹 — 改为「不声明 `repr(C)`」 — 依据: outline-ch34:§3.2
- [P3] §3.7 — 标题「三种情形会破坏它」下面的①写明在 `stack_top` 已 16 字节对齐时「恰好合法」，标题与正文不符 — 标题改为「三种改法的影响」，或把①限定为「未对齐且三条都去掉」 — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约

## Verdicts
- §3 OK — 对照: outline-ch34:§Ch3 大纲（Rust 设计决策）, outline-ch34:§本质 / 大纲原则, code:§Ch2. 四条不变量
- §3.0 OK — 对照: outline-ch34:§02-higher-half-kernel — Ch3&&Ch4 大纲, outline-ch34:§构件声明
- §3.1 OK — 对照: outline-ch34:§3.1, code:§Ch3. 决策清单, fact:fact#F1
- §3.2 OK — 对照: outline-ch34:§3.2, code:§Ch3. 决策清单, fact:fact#F4
- §3.3 OK — 对照: outline-ch34:§3.3, code:§Ch3. 决策清单, fact:fact#F1
- §3.4 OK — 对照: outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — 对照: outline-ch34:§3.5, code:§Ch2. 四条不变量, fact:fact#F1
- §3.6 OPEN — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.7 OK — 对照: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.8 OK — 对照: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §失败现场： OK — 对照: outline-ch34:§构件声明, code:§Ch2. 四条不变量
- §小结 OK — 对照: outline-ch34:§构件声明, outline-ch34:§Ch3 大纲（Rust 设计决策）
- §术语 OK — 对照: outline-ch34:§构件声明
- §4 OK — 对照: outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.0 OK — 对照: outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — 对照: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1
- §4.2 OK — 对照: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — 对照: outline-ch34:§4.3/4.4 建根与成对跳转, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §4.4 OK — 对照: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.5 OK — 对照: outline-ch34:§4.5/4.6 完整路径与 C 对照, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.6 OK — 对照: outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F2, fact:fact#F3
- §小结 OK — 对照: outline-ch34:§构件声明
- §术语 OK — 对照: outline-ch34:§构件声明

## Probes
- 缺数字: §4.1 与 §4.5.1 都没有给出 aarch64 的 KERNEL_VIRT_BASE/KERNEL_PHYS_BASE 数值（§4.5.1 只摘 riscv64 三个值），查 aarch64 的 AT() 平移量要另开 os/kernel-image/aarch64.ld。
- 回读: §3.1 的形态/路径表与 §3.8 的接收路径表各承担一部分分类，拼完整控制流要往返 §4.5 的 A/B/C 路径块与 §3.7 的契约表。

SUBAGENT WORK END
