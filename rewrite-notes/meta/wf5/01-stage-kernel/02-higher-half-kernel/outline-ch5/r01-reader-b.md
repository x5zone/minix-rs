<!-- wf5 {"body_sha": "5ae7111327119bc3d6af7a2fa1c4172c76c61ed1aac5b1fa7e9a73a1850ba519", "commit": "d72e5cde1c2d1615f990cf9ebeaffc587dc67c5c", "dispatch": "ses_wf502higheoutline01readerb0af020400a3", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r01-856136f8/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P0] §5.2 — 代码锚点 `os/kernel-image/src/bootface.rs:KERN_SIZE` 在源码中不成立：`bootface.rs` 里没有 `KERN_SIZE`（它定义在 `bootface_common.rs`），单个常量也支撑不了「能按编号定位断言」，L0–L10 的权威清单在 `os/kernel-image/check-layout.sh`（L9 才引用 `KERN_SIZE`）。最小修法：改为 `os/kernel-image/src/bootface_common.rs:KERN_SIZE`，并补 `os/kernel-image/check-layout.sh` 的 L0–L10 清单与一个可解析的 `#[test]`（如 `os/kernel-image/src/gates.rs:bootface_layout_constants_are_pinned`）。依据: §5.2, code:§Ch4. 衔接声明
- [P1] §Ch5 大纲（测试） — 本单元约束要求锚点可解析到 `#[test]`（C1.8(d)），但 §5.1–§5.4 的四个锚点分别是函数 `compute_kernel_layout`、常量 `KERN_SIZE`、宏 `boot_stage`、函数 `boot_validate_and_prepare`，没有一个指向 `#[test]`，测试章没有可执行的测试落点。最小修法：每节至少给一个 `#[test]` 锚点（§5.1 `os/boot-shim/src/loader.rs:test_compute_kernel_layout_from_mock_elf`、§5.2 `os/kernel-image/src/gates.rs:bootface_layout_constants_are_pinned`、§5.4 `os/kernel/src/lib.rs:test_boot_rejects_unaligned_kern_virt_base`；§5.3 若只有 QEMU 脚本证据，写明理由并给可解析的替代锚点）。依据: §Ch5 大纲（测试）, §5.1, §5.2, §5.3, §5.4
- [P2] §5.1 — 讲什么承诺「解析器、装载器、建表」三层单测，却只给了装载器一个锚点，读不出「每层单测证明的语义」。最小修法：补 `os/libs/minix-elf/src/lib.rs` 与 `os/kernel-image/src/gates.rs` 的 `#[test]` 锚点，或把「每层」收窄为「装载器」。依据: §5.1, §本质 / 大纲原则
- [P2] §5.4 — 「机制→需要证明什么」只有一个生产函数锚点，读不出反向映射，也没有把本质承诺的「每条不变量」落到 J1–J4。最小修法：把 5.4 写成 J1–J4 × 证据层 × 能证明/不能证明 的对照表，锚点给对应的 `#[test]` 集合。依据: §5.4, §本质 / 大纲原则, code:§Ch2. 四条不变量
- [P3] §构件声明 — 术语候选没有按模板给「为何」，「反转核对」也不是通行说法，读者无法判断它指机制→证据的反向映射。最小修法：写成「反向核对（机制→证据）：为何必要」，或删去该项。依据: §构件声明

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — 对照: §本质 / 大纲原则, §Ch5 大纲（测试）；主线与四节齐全、节序无倒置
- §本质 / 大纲原则 OK — 对照: §02-higher-half-kernel — Ch5 大纲, code:§Ch2. 四条不变量；「不变量→可执行证据、区分能证/不能证」与 J1–J4 同轴，三架构句点明判据同一
- §构件声明 OK — 对照: §02-higher-half-kernel — Ch5 大纲；章角色句、小结理由、术语 4 条、失败对照仅 Ch3 规则下为「无」均成立（P3 只涉措辞）
- §Ch5 大纲（测试） OPEN — 依据: §Ch5 大纲（测试）, §5.1, §5.2, §5.3, §5.4
- §5.1 OPEN — 依据: §5.1, §本质 / 大纲原则
- §5.2 OPEN — 依据: §5.2, code:§Ch4. 衔接声明
- §5.3 OK — 对照: §5.3, code:§Ch3. 决策清单；路标宏 `boot_stage` 是串口路标的出处，位置在布局断言之后合理
- §5.4 OPEN — 依据: §5.4, code:§Ch2. 四条不变量

## Probes
- 盲重建: 由本质与知识点清单重建为「宿主单测→布局断言→真机路标→反向核对」四段，不给节序也得到 5.1→5.2→5.3→5.4
- 盲重建分歧: 无；实际检验的依赖边 Ch5.2 → Ch5.3（布局断言先立判据，真机门链再按同一判据验）

SUBAGENT WORK END
