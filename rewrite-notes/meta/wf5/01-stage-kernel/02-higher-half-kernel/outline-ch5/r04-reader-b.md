<!-- wf5 {"body_sha": "e3abfdb9b526d7307b1dcd97fa00cfd67540bd069faa4af0e5681f2da3ba1e54", "commit": "8130103151d508392750312c8313c24901060e7e", "dispatch": "ses_wf502higheoutline04reader255da9ef7ec1", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r04-0fd8ef1a/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r04", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §5.2 — L7 的对账对象只写了「引导栈符号落末段」，漏了 check-layout.sh 的「跨度 64 KiB、栈顶 = __bss_end」，而 design 的 J2 也明确要求「栈在 .bss 尾部（kernel_boot_stack_top == __bss_end）」，本节又自称唯一权威清单，读者会漏掉栈顶对齐这一最关键的漂移。最小修法：把 L7 改写成「引导栈符号存在、跨 64 KiB、栈顶 = __bss_end、落在末段」。依据: §5.2, code:§Ch2. 四条不变量
- [P2] §5.4 — J1/J2 两行与 design Ch2 的判据表不对齐：J2 只列 L5/L7/L9，design 写的是 L5/L7/L9/L10；J1 只列 L4/L3c，design 还含 `kernel.lds`/`*.ld` 的 `AT()` 一致，而同节 M1 把 C 侧 AT() 只算静态阅读，J1 却标「可证」。最小修法：J2 补 L10；J1 补 AT() 一致，或改标「部分可证（C 侧 AT() 仅静态阅读）」。依据: §5.4, code:§Ch2. 四条不变量
- [P3] §5.2 — 边界句里的 arch `link.ld` 形态在现行代码里不存在（os/kernel/src/arch/*/ 下没有 .ld，git 也未跟踪），design.v4 也不再定义这种形态，读者会去找一个不存在的脚本。最小修法：删去这半句，或改成实际存在的载体 link.ld。依据: §5.2, code:§Ch3. 决策清单

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §本质 / 大纲原则, code:§Ch2. 四条不变量
- §构件声明 OK — §构件声明, §本质 / 大纲原则
- §Ch5 大纲（测试） OK — §Ch5 大纲（测试）, §本质 / 大纲原则
- §5.1 OK — §5.1, fact:fact#F4
- §5.2 OPEN — 依据: §5.2, code:§Ch2. 四条不变量
- §5.3 OK — §5.3, code:§Ch4. 衔接声明
- §5.4 OPEN — 依据: §5.4, code:§Ch2. 四条不变量

## Probes
- 盲重建: 只给本质与知识点，我重建的 Ch5 是四块：宿主无硬件测试、静态布局断言 L0–L10、真机启动链（路标与 SP/PC/FP）、机制到证据的反向核对与边界。
- 依赖边: Ch5.1 → Ch5.4；Ch5.2 → Ch5.4；Ch5.3 → Ch5.4（前三节各自提供 §5.4 的证据来源）。
- 节序对比: §5.1 实际位置 1 / 依赖图要求 1 / 无分叉；§5.2 实际 2 / 要求 2 / 无分叉；§5.3 实际 3 / 要求 3 / 无分叉；§5.4 实际 4 / 要求 4 / 无分叉。
- 盲重建分歧: 无（重建的四块与 §5.1–§5.4 一一对应）。
- 大纲读者问句: §5.1 读到这里我以为已经知道 J1–J4 的判据，但本章只到 §5.4 才把每条不变量和证据并排；若前文 Ch2 没给定义，这就是前向依赖。
- 大纲读者问句: §5.2 我以为 L7 只查栈符号在末段，但脚本还查 64 KiB 与栈顶 = __bss_end，本节没给（见 Finding）。
- 大纲读者问句: §5.3 我以为 PC 判据就是「在高半」，但本节才说 x86_64/aarch64 看镜像内、riscv64 才看高半。
- 大纲读者问句: §5.4 我以为 M1–M13 沿用的是设计章 M-1–M11，但本节才声明两套编号不是同一套。
- 构件声明: 四项均过——章首第一句给章角色、小结理由可核对、四个术语各带「为何」、失败对照为「无」且只在 Ch3 出现。
- 三架构: §本质 与 §5.3 都点明语义同一、表达式因架构而异，没有只并列三种机制。
- 越界: 无；三层证据与边界都落在 Ch5 的测试主题内，没有越权讲实现机制。
- 未读懂处: §5.2 的「自引导面」要结合 bootface 才明白，建议正文首次出现时给一句解释。
- 可删句: 无（各句都承担节序、证据或边界信息）。
- 回读: §5.2 的失败形态一句把链接期 ASSERT、L5、真机 NoKernelPageSize 三层压在一起，要回读才分清先后。
- 结构判定: 节序成立，无前向依赖；阻断项是 §5.2 的 L7 清单不全与 §5.4 的 J1/J2 证据映射不全。

SUBAGENT WORK END
