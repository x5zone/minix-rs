<!-- wf5 {"body_sha": "8703c91dadb70bd0ee5a40e73bf20300969cc5363df0a250ac4f04a2dbe90b9a", "commit": "eae1d3cf2c050f84b4a926822e0795a34b2e17bb", "dispatch": "ses_wf501bootbodych302design4a40054ad777", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r02-6a519c85/artifact/body-ch34-d3a8ec43.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r02-6a519c85/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r02", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "601c4a3bc94323beae1d5763c532457b75efb85195bd311433c0c4ad535ee128", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "eb4b2605e1fb713319143ac5f8d97f3abdad2ed294665d0a3674f2036e4b8522"}} -->
## Findings
- [P2] §3.2 — 字段计数的两种口径在同一段内冲突：先说 `KernelInfo` 结构本身只有 `report` 与 `authority` 两个字段，随后又把「本结构的字段数」说成 16 → 13 → 14 → 10 — 把「本结构的字段数」改为「本结构的语义载荷字段数」，并在 10 字段列表前补「这 10 个语义字段是」 — 依据: outline-ch34:§3.2, code:§Ch1. 核心抽象
- [P2] §3.2 — 参数表容量行把 C 的行为概括为「只丢当前条」，但 `mb_set_param` 在容量检查前已删除首条同名旧记录，容量不足时旧值也会丢失（同表第 1 行已说明删除语义） — 把该行 C 行为/可观察列改为「先删同名旧条，再因容量丢当前条；旧值也可能缺失；后面的词仍逐条再试」 — 依据: outline-ch34:§3.2, fact:fact#F1
- [P2] §4.4 — authority 行的 U-Boot 分支写成「发送侧为 `RamAuthority::DTB`」，但 U-Boot shim 实际把 `InputObjectId::DtbBootInput` 交给 `Serializer::new`，由 wire tag 0 解码成 `RamAuthority::DTB`；只有直核面把 `RamAuthority::DTB` 作为 `store_boot_report`/`arch_boot` 实参 — 改为「U-Boot shim 发送侧传 `InputObjectId::DtbBootInput`，wire tag 0 解码为 `RamAuthority::DTB`」 — 依据: code:§Ch3. 决策清单, outline-ch34:§4.4
- [P2] §4.5 — `SOURCE_RECORD_STORE` 的消费字段写成 `validate_requiring_sources` 与 `KernelInfo::validate`，冻结代码没有 `KernelInfo::validate`；宽松入口是 `BootReport::validate_before_tables`（内部 `validate_view(None)`），严格入口是 `validate_requiring_sources` — 改为「`validate_requiring_sources` 与 `BootReport::validate_before_tables`」 — 依据: outline-ch34:§4.5, code:§Ch3. 决策清单
- [P3] §3.1 — §3.1.1 的现状表把「切换结果与旧方案收口见 §3.2 的收口记录」指向一个已不存在的标题：§3.2 的块现名「交接形状（现状口径）」 — 把「收口记录」改为「交接形状（现状口径）」 — 依据: outline-ch34:§3.1
- [P3] §3.2 — §3.2.2.1 的 ARCH 取值行把 Rust 行为固定为 `ARCH=x86_64`，而 `arch_name()` 按编译目标返回 x86_64/aarch64/riscv64；三架构读者会读到错误值 — 改为 `ARCH=<编译目标>`（例如 x86_64 上为 `ARCH=x86_64`） — 依据: outline-ch34:§3.2
- [P3] §3.5 — §3.5.2 说 `os/kernel/Cargo.toml` 的依赖是五个 crate，实际 `[dependencies]` 还有 `bitflags` — 在清单末尾补「以及 `bitflags`」 — 依据: outline-ch34:§3.5
- [P3] §3.7 — 「缺来源记录 → `FreeSpanWithoutMemorySource`」只列了 free 表的审计错误；reserved 表缺失来源时是 `ReservedSpanWithoutSource` — 把该落点写成两个错误名 — 依据: outline-ch34:§3.7
- [P3] §4.7 — `add_memmap` 行的 Rust 落点把 `build_memmaps` 与生产入口并列，但 `build_memmaps` 只在 `qemu-test-kernels` 下编译（设计 Ch4 也写「仅 QEMU 测试路径」） — 给 `build_memmaps` 加「QEMU 测试路径」限定 — 依据: code:§Ch4. 衔接声明, outline-ch34:§4.7

## Verdicts
- §3 OK — 依据: outline-ch34:§本质 / 大纲原则, code:§Ch1. 核心抽象
- §3.1 RESOLVED — F-b253db9f740d — "i386 C 路径仍是 Multiboot；earm 端口走 bootargs"
- §3.2 OPEN — 依据: outline-ch34:§3.2, code:§Ch1. 核心抽象
- §3.2 RESOLVED — F-0b8f5588d784 — "已删除的 `KernelInfo.user_sp` 曾与 `KinfoStruct.user_sp` 同名不同物"
- §3.2 RESOLVED — F-f26dbe588054 — "显式 4 B `_padding` 尾部对齐填充并保证零值"
- §3.3 RESOLVED — F-2e1bd23374c4 — "投影前还有三道必须写明的判据"
- §3.4 RESOLVED — F-21895b26fd88 — "bump 区间按 01 的交接约定续接，不归设计侧 I3"
- §3.5 OK — 依据: outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — 依据: outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — 依据: outline-ch34:§3.7, code:§Ch3. 决策清单
- §3.8 OK — 依据: outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — 依据: outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — 依据: outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 OK — 依据: outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.4 OPEN — 依据: code:§Ch4. 衔接声明, outline-ch34:§4.4
- §4.5 OPEN — 依据: outline-ch34:§4.5, code:§Ch3. 决策清单
- §4.6 OK — 依据: outline-ch34:§4.6, code:§Ch4. 衔接声明
- §4.7 OK — 依据: outline-ch34:§4.7, code:§Ch4. 衔接声明
- §4.8 OK — 依据: outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.9 OK — 依据: outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明

## Probes
- 回读: §3.2.2.1 的容量行与 C `mb_set_param` 的删除顺序对不上；其余九行逐字对照过一遍。
- 结构判定: §3 的四个不变量与 §4 的六个落地区、两条接收链在 §3.7/§4.1/§4.5/§4.8 对得上。
- 可删句: §3.4.3 的「那一步的教训值得留一句」是写作元注释，可并入前句。
- 未读懂处: §4.6 的「VmBootAllocator 的已用后缀是同段内的另一笔」指哪份记录，正文没有展开。

SUBAGENT WORK END
