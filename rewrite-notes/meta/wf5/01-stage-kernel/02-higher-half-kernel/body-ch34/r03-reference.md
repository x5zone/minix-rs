<!-- wf5 {"body_sha": "4316753ae4b2e8e154b974d24bfbe5c2e31e80db29b050a832339ff1264fab11", "commit": "af038a70a19f77f9967427c0ef09d4778e0e27e5", "dispatch": "ses_wf502highebodych303refere368c71165986", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r03-4e73f062/artifact/body-ch34-2fee8dd7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r03-4e73f062/reference.prompt.md": 1.0}, "role": "reference", "round": "r03", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "df744ef5ad3eed17d13eb2edfb86a4a16939ec2f1c3871287a61d73c6ad045a6"}} -->
## Findings
- [P3] §3.2 — 代码注释夹带内部编号「（I-48/D-084）」与不可查证的旧态表述「旧缺口已经关闭」「不再走 `InvalidSegment`」，读者既查不到编号也无从对照旧缺口 — 删去编号括注，并把这句改成现状陈述（「畸形段以 `Err` 浮出，调用方须在第一个 `Err` 短路」） — 依据: §3.2, fact:fact#F4
- [P3] §3.6 — 正文使用 `M-10`、`M-11` 两个无定义的设计编号，读者在本篇内查不到其出处 — 去掉编号前缀，直接保留「分配器换手用单一 `resume(base, next, end)`」与「Step 1 只铺最小恒等窗口」两条约束 — 依据: §3.6, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- [P3] §4.2 — 标题「去掉重叠检测会怎样（第二处）」没有对应的「第一处」标号，按指路回找会落空 — 删去「（第二处）」 — 依据: §4.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- [P3] §4.5 — 夹带读者无法查证的修改史与内部裁决编号（「**不再**被解释成」「已在 D01 裁决项 3 删除（仓内从未有生产者）」「`init` 已不存在」） — 改写为当前事实：接收臂 `arena_pa == 0` 只作诚实停机；`a2` 不再列为入口参数；删去「`init` 已不存在」 — 依据: §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照

## Verdicts
- §3 OK — §3, outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.0 OK — §3, outline-ch34:§本质 / 大纲原则
- §3.1 OK — §3.1, outline-ch34:§3.1
- §3.2 OK — §3.2, outline-ch34:§3.2
- §3.3 OK — §3.3, outline-ch34:§3.3
- §3.4 OK — §3.4, outline-ch34:§3.4
- §3.5 OK — §3.5, outline-ch34:§3.5
- §3.6 OK — §3.6, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.7 OK — §3.7, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.8 OK — §3.8, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — §3, outline-ch34:§3.1
- §4 OK — §4, outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — §4, outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — §4.1, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OK — §4.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.4 OK — §4.4, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.5 OK — §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — §4.6, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.3 RESOLVED — F-4b203b909a0b — "`jump_to_kmain` 的 asm 内，x86_64 与 aarch64 再对齐一次（x86_64 另按 psABI 做 `sub rsp, 8` 调整）"
- §4.3 RESOLVED — F-b625ca7d5708 — "riscv64 没有对齐指令、依赖 `kern_stack_top` 已由 `boot_validate_and_prepare` 预检保证对齐"

## Probes
- 缺数字: §3.1 的表只给四个布局量的字段去向与归属，未给三份脚本的基址常量数值，查具体值要回 §4.1 或 §4.5
- 回读: §4.6 阶段对照表的 `L0–L10` 与 §2.1/§2.2/§2.3/§2.5 指路都要回 §3.1 所指的 §5.2 查断言含义
- 缺失速查: 本章没有 L3b/L5/L6a/L7/L9 的集中释义表，各节只能靠行内括注或跳 §5.2
- 结构判定: §3.1、§4.4、§4.5 的速查表可在本页直接定位；§4.4 三架构步骤对照表把机制差异与同一契约并排给出
- 回读: §3.4 出现的 Step 1 与 §3.6 的 Step 编号要在 §3.6 和 §4.3 才能对上，随机打开 §3.4 时需前后跳一次

SUBAGENT WORK END
