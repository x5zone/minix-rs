<!-- wf5 {"body_sha": "17835f16b73bf238df13d5736bb3a76aa33502780becb63ef4f5c6183a6bec77", "commit": "fce5ba42c3ba59f82bdf40e81f3972fe7bef874a", "dispatch": "ses_wf502highebodych301beginn5036159a3a2b", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r01-a8a74c30/artifact/body-ch34-29bf813c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r01-a8a74c30/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "df744ef5ad3eed17d13eb2edfb86a4a16939ec2f1c3871287a61d73c6ad045a6"}} -->
## Findings
- [P0] §3.4 — 正文把 `split_huge` 列成 `Paging` 的成员并据此数出「24 个成员（`PAGE_SIZE` 与 23 个方法）」，但 M-5 与源码都把 `split_huge` 放在 `HugePages`（`HugePages: Paging`），`Paging` 实际是 23 个成员（`PAGE_SIZE` + 22 个方法），读者会得到一个错误的 trait 边界。最小修法：从 `Paging` 成员表删掉 `split_huge`、计数改为 23，并把 `split_huge` 作为「大页机制只放 `HugePages`」的正面例证。依据: code:§Ch3. 决策清单, outline-ch34:§3.4
- [P2] §3.3 — 大纲要求 §3.3 讲「引导栈 `kernel_boot_stack_top == __bss_end` 若落 `.bss` 中间会覆盖内核数据并造成映射错位」，正文只给了等式与栈空间算式，没有讲不成立时的后果，读者不知道这个等式为什么重要。最小修法：在栈空间那段补两三句失败后果（并指向 §5.2 的 L7 检查）。依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- [P2] §3.7 — 「下表按顺序对上这三条（第 1、2、4 行）」与表不符：三条 Safety 前置条件对应第 1、2、5 行，第 4 行是「栈顶 16 字节对齐」、第 5 行是「只调用一次」，读者按 1、2、4 去对会错位。最小修法：改成「第 1、2、5 行；第 4 行是 ③ 附带的栈对齐预检，不是独立前置条件」。依据: §3.7, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- [P2] §4.1 — 「R4 之前…本轮把三份脚本的归并补齐后…」是写作过程史：R4 与「本轮」对读者都不存在，读者无法据此判断当前布局。最小修法：改成一般化反例（漏收族的后果取决于孤儿节落在收口前还是收口后），只保留当前事实（x86_64 的 `PT_LOAD` 为 4 个）。依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- [P2] §4.3 — Step 1 的第一条长条目把窗口来源、2 MiB 取整、平台描述符、`BootWindows` 容量与 `push` 检查、公共窗口类别、`BOOT_IDENTITY_MAP_END` 以及两条 `[ARCH]` 说明压在同一段，初学者无法分层。最小修法：拆成 4–6 条短 bullet（窗口来源／取整与设备分片／容量与组装检查／公共类别与 VA 上限／`[ARCH]` 两条）。依据: §4.3, outline-ch34:§4.3/4.4 建根与成对跳转
- [P3] §3.1 — 「os/kernel/src/arch/.../link.ld 那套…都不在树内」会让读者去找不存在的文件，对理解三种形态没有贡献。最小修法：删掉这句，只留「生产布局只由 os/kernel-image/*.ld 承载」。
- [P3] §3.2 — 同一限制（`SegmentIter::new`/`parse_phdr` 的未检查加法）在前后两段各讲一遍，并带 `D2-01` 内部编号。最小修法：合并为一处，编号去掉。
- [P3] §3.2 — 「不能把『三个』读成穷举」里的「三个」没有先行指代：最近的「三个」是 loader 三道变体，不是返回点。最小修法：改写为「不能把 loader 侧的『三道』读成 `InvalidSegment` 的返回点只有三处」。
- [P3] §3.3 — 「wire v10 之前…曾…一起删除」「也已在 wire v10 删除」是版本删改史，读者不知道 wire v10 是什么。最小修法：改成备选方案口径（「若把栈顶作为 wire 字段，每通路都要重复 kern_virt_base + kern_size」）或直接删掉版本叙事。
- [P3] §3.4 — 「（2.6 已贴）」指不到任何一节：本文 §2.6 无独立内容（编号从 §2.5 直接到 §2.7），大页位的解码在 §2.4。最小修法：改成 §2.4。
- [P3] §3.5 — 「§2.2 的 961」指错了节：961 的推导在 §2.4（§2.2/§2.2A 只提到它）。最小修法：改成 §2.4。
- [P3] §失败现场： — 两条复算命令的注释与实际不符：第二条 `grep` 只证明 `segment_iter` 定义在该文件，不能证明「仓内单一实现」；「三个消费者」也与 §3.2 的五个依赖不一致。最小修法：注释改成「确认解析器入口的位置」，消费者数改成五个或删掉数目。
- [P3] §4.5 — 「发送侧曾把…现行形状是…」是交接路径的改版史。最小修法：删掉「曾」那句，只留现行形状（副本地址交给 `jump_to_kmain`）与理由。

## Verdicts
- §3 OK — 对照: §3.0, outline-ch34:§构件声明
- §3.0 OK — 对照: §3.0, outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.1 OK — 对照: §3.1, outline-ch34:§3.1
- §3.2 OK — 对照: §3.2, outline-ch34:§3.2
- §3.3 OPEN — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OPEN — 依据: code:§Ch3. 决策清单, outline-ch34:§3.4
- §3.5 OK — 对照: §3.5, outline-ch34:§3.5
- §3.6 OK — 对照: §3.6, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.7 OPEN — 依据: §3.7, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.8 OK — 对照: §3.8, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — 对照: §失败现场：, outline-ch34:§构件声明
- §4 OK — 对照: §4.0, outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — 对照: §4.0, outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OPEN — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OK — 对照: §4.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.3 OPEN — 依据: §4.3, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.4 OK — 对照: §4.4, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.5 OK — 对照: §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — 对照: §4.6, outline-ch34:§4.5/4.6 完整路径与 C 对照

## Probes
- 未读懂处: §3.7 第 3 段「第 1、2、4 行」与表对不上，三条前置条件实际落在第 1、2、5 行。
- 未读懂处: §4.4 的 riscv64 读数复算（0xffffffc00000477a + 0xffffffbf7ffe0000）读了两遍才分清加数、结果与视图差。
- 可删句: §3.1「…都不在树内」一句；§4.5「发送侧曾把…」一句。
- 回读: §4.3 的 Step 1 长条目回读两次才把恒等窗口与设备窗口两张表分开。
- 结构判定: §3 按决策分节、取舍表与失败推演交替，节奏可跟；§4.5 的四条路径图是全章最好的入口。
- 外部知识缺口: Sv39 canonical 地址的符号扩展靠 §4.1 的复算命令补上；Step 0 只在本章一笔带过，需回 01 篇。

SUBAGENT WORK END
