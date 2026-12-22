<!-- wf5 {"body_sha": "2f92c55e09f944a3f3c19c0eda20009062eecd7d22425677771314ed32c44dfe", "commit": "c24f5a7c680a7616584e4bd9d8a6b203fa1d804c", "dispatch": "ses_wf502higheoutline03instruf8710f020999", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r03-9214b7f2/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r03", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P1] §5.2 — §5.2 自称「L0–L10 唯一权威清单」，实际只点到 L0、L3b、L4、L5、L7、L9、L10，漏掉 L1、L2、L3a、L8，并把 L6 写成不存在的 L6a（`check-layout.sh` 的 L6 未分 a/b）：「能按编号说出每条断言对账什么」的学会什么无法验收。 — 按 `os/kernel-image/check-layout.sh` 的 L0–L10 逐条补齐（L3 明写 a/b/c 分工），把 L6a 改为 L6，并把该脚本列为本节锚点（如 `[check-layout.sh](os/kernel-image/check-layout.sh)`）。 — 依据: §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- [P3] §5.1 — 边界把「坏 FDT 由 QEMU 在递入前拒绝」算进宿主单测，但它不是宿主测试的覆盖项，且在 §5.4 的不可证项里重复出现。 — 从 §5.1 的边界删去这一句，只在 §5.4 保留。 — 依据: §5.1, §5.4
- [P3] §5.4 — J2 的边界写成「不收口的 C 常量锁步」，没有说是哪个 C 常量、和谁锁步、为何不能自动对账，读者读不出「不能证明什么」。 — 点名该 C 常量与对应 Rust 字面量，说明只能人工同步、没有自动断言。 — 依据: §5.4, fact:fact#F1

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §本质 / 大纲原则 OK — code:§Ch2. 四条不变量, fact:pre
- §构件声明 OK — §本质 / 大纲原则, code:§Ch4. 衔接声明
- §Ch5 大纲（测试） OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §5.1 OK — fact:fact#F4, code:§Ch4. 衔接声明
- §5.2 OPEN — 依据: §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §5.3 OK — code:§Ch2. 四条不变量, fact:fact#F3
- §5.4 OK — code:§Ch2. 四条不变量, fact:fact#F1

## Probes
- 前置缺口: 无（J1–J4 与进入高半的契约由前章建立，本章只做证据映射）
- 最强结构风险: §5.2 的 L0–L10 清单不完整，导致「按编号说出每条断言」无法验收；三层证据 → 反向核对的骨架仍成立。
- 回读: §5.2 引用 M10/M12、§5.1 引用不变量编号，而 M 编号与 J 映射到 §5.4 才展开，读者需要在两节间回读。
- 工作记忆负荷: 单章同时维护 J1–J4、L0–L10、M1–M13 三套编号，负荷偏高。

SUBAGENT WORK END
