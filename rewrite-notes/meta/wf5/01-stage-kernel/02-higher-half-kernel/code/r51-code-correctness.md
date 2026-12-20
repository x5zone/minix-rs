<!-- wf5 {"body_sha": "98c0c3754e4103b89a83f589521d90c31ccc4fdd56351625668ec46a8172248d", "commit": "6fcef1b02393054d0a425f615245e78242cf683f", "dispatch": "ses_wf502highecode51codec733798c25f75", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r51-909c6624/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r51-909c6624/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r51", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P1] §Ch4. 衔接声明 — 「`/chosen` 查找收敛到单一 `chosen_property`」与代码不符：全树没有 `chosen_property` 符号，`os/kernel-image/src/bootface_common.rs` 的 `fdt_table_pa`（:94-100）与 `fdt_bootargs`（:105-115）各自重复一遍 `all_nodes` 找 chosen 节点的循环 → 读者会以为只有一处查找，修 fdt 兼容绕行时只改一处，两处 /chosen 消费者就漂移了 — 最小修法：把查找提成一个 `chosen_property(fdt, name)` 供两处调用，或把这句改写为现状（两处独立查找） — 依据: §02-design.v4, §Ch4. 衔接声明
- [P3] §Ch2. 四条不变量 — `PageSupportError::InvalidBasePageSize` 的文档仍写「`Paging::PAGE_SIZE` is not a legal `PageSize`, or disagrees with the snapshot」，但 `BootPageSupport::validate` 只检查 `phys_addr_limit != 0`；用测试专用 `from_parts` 注入与快照不一致的基页大小时没有任何检查拒绝 → 读者会以为 validate 兜住这一支，实际只有 `detect_boot_page_support` 的 `try_from_usize` 兜 — 最小修法：删掉该分句，或在 validate 补上与架构 `PAGE_SIZE` 的一致性检查

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1
- §Ch1. 核心抽象 OK — §02-design.v4, body-ch12:§1.1
- §Ch2. 四条不变量 OK — body-ch12:§2.4, body-ch12:§2.5, fact:fact#F1
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F4, body-ch12:§2.2
- §Ch4. 衔接声明 OPEN — 依据: §02-design.v4, §Ch4. 衔接声明

## Probes
- CE-01: PASS — evidence: 表：failures []；warnings 仅 CE-02/CE-05/CE-06/CE-08（CE-01 不在其中）
- 反例: os/kernel-image/src/bootface_common.rs:place_modules — 试图用「模块源区跨 memmap 边界且紧邻 bump 池」构造越界拷贝；`in_memmap_range` 要求整段落在单一 range 内、`module_gate` 又拒 `SourceOverlapsBump`，反例不成立（核对范围：DTB 与 bump 池重叠、模块源与内核镜像相交、bump 耗尽、损坏游标）。
- 未读懂处: 无（27 个必读文件全部读完）

SUBAGENT WORK END
