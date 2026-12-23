<!-- wf5 {"body_sha": "94b42117866e7a7596e3ea1f4acdfc425e669feb42ebd84a970428f77cf96423", "commit": "50daf4eee06ab565da662465c7e3369bf290a29b", "dispatch": "ses_wf502highebodych501refere1bdffdf4e00e", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r01-ef2bf904/artifact/body-ch5-4ffb92e9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r01-ef2bf904/reference.prompt.md": 1.0}, "role": "reference", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P0] §5.1 — 测试清单与当前源码不对账：minix-elf 声称 27（给定 grep 实为 23）、loader.rs 声称 32（给定 grep 实为 47），且 test_machine_type、四条装载仿真测试、test_segment_iter_rejects_filesz_greater_than_memsz、test_load_segments_into_phys_memory_rejects_overlapping_elf 在当前源码都不存在，load_segments_into_buffer_* 也实为四条而非三条 — 按当前源码重算并整体替换名单与计数（或给出能列出全部测试名的命令） — 依据: outline-ch5:§5.1
- [P2] §5.2 — 大纲的代码锚点 bootface_layout_constants_are_pinned 与 bootface_bases_match_linker_scripts 在正文没有落点，读者查不到「bootface 常量由谁钉住」 — 在 §5.2 补一句这两个宿主测试各钉什么，§5.4 的同类锚点一并指到 — 依据: outline-ch5:§5.2
- [P3] §5.2 — L3/L6 的子断言放在表后，表行没有指路，按编号查会以为行内就是全部 — 表行补「（子断言见下）」或在行内并列 a/b/c — 依据: outline-ch5:§5.2
- [P1] §5.3 — 大纲承诺的串口路标序列（kernel: v0 enter → step0 validate ok → step1+2 mappings ok）在正文完全缺席，读者无法按路标定位卡点 — 补三行路标及各自阶段，或指到 §6.1 的症状路由 — 依据: outline-ch5:§5.3
- [P2] §5.3 — 20 行 Rust 节选与 Ch5「代码块：无」的结构判据相抵，五项判据挤在长段散文里，源码六条 FAIL 串只引了两条 PC 的，按判据排错很慢 — 改为「判据 | 共同语义 | 架构表达式 | 失败输出」表并点明语义同一、表达式各异，源码只留锚点 — 依据: outline-ch5:§5.3
- [P3] §5.3 — 「入口面」是全节核心词，正文未定义、章末术语也没有条目，读者只能从上下文猜 — 首次出现处给一句定义并在术语表补一行 — 依据: outline-ch5:§5.3
- [P1] §5.4 — 大纲要求写明的不可证项（32 位 PageSize::None 宿主不可达、坏 FDT 由 QEMU 先拒、Mock 只验签名、-> ! 时序不可观察）一项都没有，证据边界不完整 — 表后加「不可证项」清单，每项一句边界与理由 — 依据: outline-ch5:§5.4
- [P1] §5.4 — M12 写「不是常驻 CI 断言」并带「本轮复跑」，与大纲/设计「由 CI 的 kernel-layout-assertions 作业执行、本地 run_all.sh 不调用」相反，也留了过程痕迹 — 改为 CI 口径并删「本轮」 — 依据: outline-ch5:§5.2, code:§Ch4. 衔接声明
- [P2] §5.4 — M1–M13 与 §3 的 M-1–M11 形近，大纲要求点明不是同一套编号，正文没有，§5.0 又先引用 M8/M13，读者会错配 — 在 §5.4 开头加一句两者无关的说明 — 依据: outline-ch5:§5.4
- [P2] §5.4 — M7 写「名单见 §5.1」，但 §5.1 只有代表项、没有 28 条名单，M6 的「27 测试」也沿用旧数，按图索骥会落空 — 与 §5.1 的名单一起修正，或删掉指针就地列名 — 依据: outline-ch5:§5.1, outline-ch5:§5.4
- [P2] §5.4 — 「可用以下命令复算」只列 minix-elf 与 check-layout，缺 §5.1 的 boot-shim 与 §5.3 的 test-higher-half，读者要回正文翻命令 — 补齐 boot-shim 过滤命令与三架构 QEMU 调用 — 依据: outline-ch5:§5.3

## Verdicts
- §5 OK — 对照 §5, §5.0
- §5.0 OK — 对照 outline-ch5:§5.1、§5.2、§5.3、§5.4（J1–J4 映射）
- §5.1 OPEN — 依据: outline-ch5:§5.1
- §5.2 OPEN — 依据: outline-ch5:§5.2
- §5.3 OPEN — 依据: outline-ch5:§5.3
- §5.4 OPEN — 依据: outline-ch5:§5.4

## Probes
- 缺数字: §5.1 的「28 条直接相关」只给代表项，没有完整名单。
- 回读: §5.2 的「去掉 L5」段要回读才能分清 VMA 跨距与 LMA 跨度。
- 结构判定: §5.3 的判据散在代码节选与长段散文里，查单项要通读整节。

SUBAGENT WORK END
