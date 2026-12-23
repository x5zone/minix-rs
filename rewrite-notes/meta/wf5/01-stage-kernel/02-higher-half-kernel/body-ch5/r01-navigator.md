<!-- wf5 {"body_sha": "88519734eb284c5adacb78a3b869ecf1816e424ce2b35f8d6fbf9e3380c6071b", "commit": "50daf4eee06ab565da662465c7e3369bf290a29b", "dispatch": "ses_wf502highebodych501naviga6c055b90a6b9", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r01-ef2bf904/artifact/body-ch5-4ffb92e9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r01-ef2bf904/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P1] §5.2 — §5.2 没有按大纲交代 L0–L10 由 CI 的 kernel-layout-assertions 作业执行（run_all.sh 不调用），§5.4 的 M12 又把它记成「一次性手工，不是常驻 CI 断言」，读者无法判断这条证据的持续性。 — 在 §5.2 末写明该 CI 作业执行、run_all.sh 不调用，并把 M12 的覆盖状态与证据改成 CI 断言。 — 依据: outline-ch5:§5.2
- [P1] §5.3 — 缺启动阶段的路标序列（kernel: v0 enter → step0 validate ok → step1+2 mappings ok），读者无法从串口输出判断启动卡在哪一步。 — 补一段按阶段排列的路标与「缺哪条即卡在哪步」的对照。 — 依据: outline-ch5:§5.3
- [P1] §5.4 — 覆盖状态只有「已覆盖/部分覆盖」，没有大纲要求的四项不可证项（32 位 PageSize::None 宿主不可达、坏 FDT 由 QEMU 先拒、Mock 只验签名、-> ! 时序不可观察），读者会把部分覆盖误当成全部证据边界。 — 在表后补一行不可证项清单（或给相应行加「不可证」状态与理由）。 — 依据: outline-ch5:§5.4
- [P2] §5.1 — boot-shim 的 28 条相关测试挤在一句里罗列，而 minix-elf 那边有四族表，这一半无法按对象跳读。 — 照 minix-elf 的样子按对象分族补表（布局/缓冲区/物理装载/模块）。 — 依据: §5.0
- [P2] §5.4 — M11 的「现有证据」用了 NK4-A，这个编号在本篇只出现这一次、没有定义，读者无法知道它指什么。 — 换成一句自足的描述，或删掉编号只留结论。 — 依据: §5.4
- [P2] §5.4 — 术语把 test-higher-half 定义成 x86_64 载体，而 §5.3 与 §3.1 都按三架构载体使用（另有 -aarch64/-riscv64 变体），读者会以为后两者的判据不适用。 — 改成「三架构入口面测试载体的总称」并列出变体名。 — 依据: §5.3
- [P3] §5.4 — 两处指路不准：M2 的正文位置写 §2.2（两段式布局在 §2.2A），反转面前言写「那份视角在 §5.1–§5.2」（现有测试视角还包括 §5.3）。 — 分别改为 §2.2A 与 §5.1–§5.3。 — 依据: §5.4
- [P3] §5.4 — 小结与术语是 H4、挂在 §5.4 下，而第 3、4 章的同类小节是章级 H3，扫标题时本章看不到自己的结论。 — 提升为 ### 小结 / ### 术语。 — 依据: §5.4

## Verdicts
- §5 OK — 依据: §5.0, §5.1, §5.2, §5.3, §5.4
- §5.0 OK — 依据: §5.1, §5.2, §5.3, §5.4
- §5.1 OPEN — 依据: §5.0
- §5.2 OPEN — 依据: outline-ch5:§5.2
- §5.3 OPEN — 依据: outline-ch5:§5.3
- §5.4 OPEN — 依据: §5.3, outline-ch5:§5.4

## Probes
- 跳读点: §5.4 的 M1–M13 表可按 §5.0 的 J1–J4 行先定位再回查，不必先读 §5.1–§5.3 的完整测试名单。
- 结构判定: §5.1–§5.3 是三层的平铺，可任选一层读；§5.4 是反转面，需先有前三节的概念。

SUBAGENT WORK END
