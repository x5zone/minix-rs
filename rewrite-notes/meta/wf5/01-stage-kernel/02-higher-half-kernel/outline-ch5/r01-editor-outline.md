<!-- wf5 {"body_sha": "e24905abd7a80a558a31c7bb3c8c1eb0dc57ed7e1757af80a3a8181bd50195db", "commit": "d72e5cde1c2d1615f990cf9ebeaffc587dc67c5c", "dispatch": "ses_wf502higheoutline01editor345515e732dc", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r01-856136f8/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P1] §02-higher-half-kernel — Ch5 大纲 — 全章四个代码锚点都不是 #[test]（compute_kernel_layout、KERN_SIZE、boot_stage、boot_validate_and_prepare 都是生产符号），C1.8(d) 要求的「可解析到 #[test] 的锚点」一处也没有，H2 锚点不成立。 — 至少把 §5.1/§5.2/§5.4 的锚点换成钉住该节主张的 #[test]（如 test_compute_kernel_layout_from_mock_elf、bootface_layout_constants_are_pinned、test_boot_rejects_unaligned_kern_stack_top），§5.3 若无对应 #[test] 可保留路标宏锚点。 — 依据: §Ch5 大纲（测试）, code:§Ch2. 四条不变量
- [P2] §Ch5 大纲（测试） — 本质承诺「把每条不变量映射到可执行证据」，但四节没有一处点名 J1–J4，读者无法核对哪条不变量由哪层证据守住、哪条不可证。 — 在 §5.2 或 §5.4 加一张 J1–J4 → L 断言/真机门/不可证项的对照表，并把 design 已登记的已知限制列进「不能证明」一栏。 — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- [P1] §构件声明 — 术语候选只有四个名词（宿主单测；布局契约 L0–L10；真机串口路标；反转核对），没有「为何」，正是 brief 判 HARD 的名词堆列表。 — 每个词补一句为何需要它（≤4 个，例如「宿主单测：证明解析与装载语义」）。 — 依据: §构件声明, §本质 / 大纲原则
- [P2] §构件声明 — 构件声明写成四条无序列表，而 outline-template 要求逐章表格（Ch | 章首第一句 | 小结 | 术语候选（词：为何） | 失败对照）；outline-contract-check 因兼容分支放过，但模板的 D-OUTLINE 形态未满足。 — 改成单行表格：Ch5 | 本章从「跑过测试不等于语义正确」出发，追问每条不变量由哪层证据守住。 | 需要（三层证据的分工是判断镜像语义是否成立的总纲） | 宿主单测：…；布局契约 L0–L10：… | 无。 — 依据: §构件声明, §02-higher-half-kernel — Ch5 大纲
- [P2] §5.1 — 「建表」的宿主单测与 §5.2 的布局对账重叠，教学要点「先讲覆盖再讲边界」也没有定义边界是什么，作者不知道这一节该收在哪。 — 把「建表」拆开：布局常量与 L 断言归 §5.2，本节只讲解析/装载/内核逻辑；教学要点改写为「先列每层覆盖的语义，再用一个未覆盖的臂（32 位 PageSize::None、坏 FDT 由 QEMU 先拒）说明边界的代价」。 — 依据: §5.1, §5.2
- [P1] §5.2 — 代码锚点 os/kernel-image/src/bootface.rs:KERN_SIZE 在 bootface.rs 里不存在（KERN_SIZE 是 bootface_common.rs 的 pub(crate) const），锚点与源码不符，也不支持「按编号定位断言」，H2 锚点不成立。 — 换成真正钉住布局常量的 #[test]（os/kernel-image/src/gates.rs:bootface_layout_constants_are_pinned 或 bootface_bases_match_linker_scripts），或直接锚到 check-layout.sh 的 L 断言清单。 — 依据: §5.2, code:§Ch4. 衔接声明
- [P1] §5.2 — 学会什么只有「能按编号定位断言」，讲什么只有「断言清单及各条对账对象」，这一节退化成 L0–L10 索引：没有可检查问法、具体例子、失败形态或边界，命中 H1。 — 学会什么改为「能说出每条 L 断言对账什么、失败时哪层证据先红」，教学要点用一个具体失败串起来（如 L9 跨距 ≠ KERN_SIZE）。 — 依据: §5.2, §本质 / 大纲原则
- [P3] §5.3 — 本质声明 §5.3 对三架构「判据同一」，但 design 写明 qemu_test 的 SP 判据是 x86 sp + 24 == kern_stack_top、aarch64/riscv64 sp == kern_stack_top，逐字读会以为三架构同式。 — 在讲什么或教学要点补一句「语义同一、表达式因架构而异」。 — 依据: §5.3, code:§Ch4. 衔接声明
- [P1] §5.4 — 「机制→需要证明什么的反向映射」只是 §5.1–§5.3 的反向复述，学会什么「能判断某机制是否可证」没有具体机制、例子、失败形态或边界，命中 H1。 — 把本节固定为已知限制清单：每条写「机制 → 能证/只可间接证/不可证 → 为什么」（如 32 位 PageSize::None 宿主不可达、坏 FDT 由 QEMU 先拒、run_all.sh 不跑 check-layout.sh、Mock 只验签名、`-> !` 时序不可观察）。 — 依据: §5.4, §本质 / 大纲原则

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OPEN — 依据: §Ch5 大纲（测试）, code:§Ch2. 四条不变量
- §本质 / 大纲原则 OK — §02-higher-half-kernel — Ch5 大纲, code:§Ch2. 四条不变量
- §构件声明 OPEN — 依据: §构件声明, §本质 / 大纲原则
- §Ch5 大纲（测试） OPEN — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §5.1 OPEN — 依据: §5.1, §5.2
- §5.2 OPEN — 依据: §5.2, §Ch5 大纲（测试）
- §5.3 OK — §Ch5 大纲（测试）, code:§Ch4. 衔接声明, fact:fact#F3
- §5.4 OPEN — 依据: §5.4, §本质 / 大纲原则

## Probes
- 结构判定: 四节按「三层证据 → 反向核对」排列，5.1/5.2/5.3 各占一层，5.4 收束；顺序成立，但 5.4 与前三节反向重复。
- 结构冗余: §5.4 与 §5.1–§5.3 的反向映射重复，读不到新增的可检验物。
- 最强结构风险: §5.2 若逐条罗列 L0–L10 会退化成索引，只有补上失败形态（如 L9 跨距 ≠ KERN_SIZE）才立得住。
- 未读懂处: §5.1 的「建表」未定义指哪张表（bootface 常量表还是页表），与 §5.2 的边界因此不清。

SUBAGENT WORK END
