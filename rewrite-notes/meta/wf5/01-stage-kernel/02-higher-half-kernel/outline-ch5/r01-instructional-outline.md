<!-- wf5 {"body_sha": "1a7c3b688d58ec0316591c013fcb07ffa9fac59b4cb1cc259b3c671cefde1379", "commit": "d72e5cde1c2d1615f990cf9ebeaffc587dc67c5c", "dispatch": "ses_wf502higheoutline01instru4b16adfc7d3a", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r01-856136f8/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P1] §02-higher-half-kernel — Ch5 大纲 — 本质承诺「把每条不变量映射到可执行证据、区分能证明什么与不能证明什么」，但 §5.1–§5.4 没有一节按 J1–J4 对账，也没有一处写「不能证明」的边界。 — 最小修法：在 §5.4 增一张 J1–J4 → 证据层 → 可证/不可证 的对照表（不可证项可举宿主不覆盖的 32 位专用臂、由 QEMU 先拒的坏 FDT），或让 §5.1–§5.3 各节点名覆盖哪几条不变量。 — 依据: §02-higher-half-kernel — Ch5 大纲, code:§Ch2. 四条不变量
- [P2] §本质 / 大纲原则 — 三架构行把 §5.2 的 L0–L10 整体算作三架构同判，但 L10 只在 x86_64 判 C 段归属（check-layout.sh 的 WHICH 分支），设计 Ch4 也只把 L9 列为三架构同判。 — 最小修法：改为「L9 与 §5.3 的三份测试内核三架构同判；L10 仅 x86_64」。 — 依据: §本质 / 大纲原则, code:§Ch4. 衔接声明
- [P1] §构件声明 — 术语候选四条只列词、没有「为何需要」，四项声明缺一项的实质。 — 最小修法：每条写成「词：为何」（如「宿主单测：证明解析/装载/建表在无硬件时的语义」「布局契约 L0–L10：把镜像不变量落成可对账的数字」「真机串口路标：证明分页开启与进入高半在真实启动路径上成立」「反转核对：判断某机制有没有证据」）。 — 依据: §构件声明, §本质 / 大纲原则
- [P2] §Ch5 大纲（测试） — 章末掌握物不明确：§5.4 只写「能判断某机制是否可证」，没有点名读者离开本章时带走的具体产物。 — 最小修法：在 §5.4 的学会什么或教学要点里点名掌握物（如「机制→证据→可证/不可证的对照表」）。 — 依据: §Ch5 大纲（测试）, §5.4
- [P1] §5.1 — 简略提纲：只有一句覆盖描述，没有具体例子、失败形态与边界（H1）。 — 最小修法：补一个具体测试（如 test_compute_kernel_layout_rejects_image_without_load_segments 的 NoLoadSegments）、一个边界（零长 PT_LOAD 得零 KERN_SIZE）和一条可检查问法（「这条单测失败时哪条不变量被破坏？」）。 — 依据: §5.1, fact:fact#F4
- [P1] §5.2 — 简略提纲：只写「唯一权威断言清单及各条对账对象」，没有节点名、具体例子、失败形态与边界（H1），「对账对象」也没说明是谁。 — 最小修法：列出 L0–L10 的骨架（如 L5 跨距 2 MiB、L9 跨距=KERN_SIZE、L10 仅 x86 的 C 段归属），给一个失败形态（如 L9 与 KERN_SIZE 不等）和一条可检查问法。 — 依据: §5.2, code:§Ch4. 衔接声明
- [P1] §5.2 — 代码锚点 [KERN_SIZE](os/kernel-image/src/bootface.rs) 不成立：bootface.rs 里没有 KERN_SIZE，它定义在 bootface_common.rs 的 pub(crate) const，由 gates.rs 的宿主测试读取（H2）。 — 最小修法：改指 [bootface_layout_constants_are_pinned](os/kernel-image/src/gates.rs) 或 [bootface_bases_match_linker_scripts](os/kernel-image/src/gates.rs)，或至少 [KERN_SIZE](os/kernel-image/src/bootface_common.rs)。 — 依据: §5.2, code:§Ch4. 衔接声明
- [P1] §5.3 — 简略提纲：只写「test-higher-half 与入口面的串口路标」，「入口面」首次出现且未定义，也没有路标序列、失败形态与边界（H1）。 — 最小修法：定义「入口面」，给出路标顺序（如 kernel: v0 enter → step0 validate ok → step1+2 mappings ok）和「缺哪条路标 → 卡在哪一步」的失败定位。 — 依据: §5.3, code:§Ch4. 衔接声明
- [P1] §5.3 — 代码锚点 [boot_stage](os/kernel/src/lib.rs) 是宏，且没有 #[test] 使用它（mock 构建下它展开为空），既不能解析到 #[test]，也不承载路标清单（H2 / C1.8(d)）。 — 最小修法：改指 test-higher-half 的测试内核（如 [main](os/qemu-tests/test-kernels/kernel/bootstrap/test-higher-half/src/main.rs)）或 kmain_verify 的宿主测试。 — 依据: §5.3, code:§Ch4. 衔接声明
- [P1] §5.4 — 简略提纲：只写「机制→需要证明什么的反向映射」，没有对照表的维度、一个具体例子、失败形态与边界（H1）。 — 最小修法：给出对照表的一行示例（如「段拷贝 → J1 vaddr−paddr 相等 → 可证：L3c/L4」）和一条可检查问法（「这个机制有没有能失败的测试？」）。 — 依据: §5.4, code:§Ch3. 决策清单

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OPEN — 依据: §02-higher-half-kernel — Ch5 大纲, code:§Ch2. 四条不变量
- §本质 / 大纲原则 OPEN — 依据: §本质 / 大纲原则, code:§Ch4. 衔接声明
- §构件声明 OPEN — 依据: §构件声明, §本质 / 大纲原则
- §Ch5 大纲（测试） OPEN — 依据: §Ch5 大纲（测试）, §5.4
- §5.1 OPEN — 依据: §5.1, fact:fact#F4
- §5.2 OPEN — 依据: §5.2, code:§Ch4. 衔接声明
- §5.3 OPEN — 依据: §5.3, code:§Ch4. 衔接声明
- §5.4 OPEN — 依据: §5.4, code:§Ch3. 决策清单

## Probes
- 前置缺口: §5.2 os/kernel-image/src/bootface.rs:KERN_SIZE —— 该文件没有这个符号，KERN_SIZE 在 bootface_common.rs 定义（pub(crate)），布局契约锚点悬空。
- 依赖图: §5.1 → §5.2 → §5.3 → §5.4 由证据弱到强、由正到反的顺序成立；唯一悬空概念是 §5.3 的「入口面」。
- 可检查问法: §5.1 的「每层单测证明的语义」没有配套问句，读者无法自测。
- 章首句: 写的是「本篇」的出发点而不是「本章」的角色，建议改「本章」并在同句点明证据章的位置。
- 三架构: 行文用「实现落点不同、判据同一」，语义等同「实现各异、语义同一」，但需补出 L10 的 x86_64 限定。
- 回读: §5.4 的「机制」没有指代对象，读者要回读 §5.1–§5.3 才知道指什么。

SUBAGENT WORK END
