<!-- wf5 {"body_sha": "e24a00ceb1a340ca4f9b0bbabd4ebcf5cc07e8397182dc7d744f933350a389d0", "commit": "6fcef1b02393054d0a425f615245e78242cf683f", "dispatch": "ses_wf502highecode51design2f5f8ae7d106", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r51-909c6624/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r51-909c6624/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r51", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P1] §Ch4. 衔接声明 — Ch4 说「/chosen 查找收敛到单一 chosen_property」，但 os/ 里没有 chosen_property：fdt_table_pa 与 fdt_bootargs 各重复一遍 all_nodes → chosen → property 查找，两处都是 3 行同形代码。 — 在 bootface_common.rs 抽 chosen_property(fdt, name) -> Option<&[u8]> 并让两处调用；若有意保留两处内联，就删掉 Ch4 这句并写明理由。 — 依据: §Ch4. 衔接声明, §02-design.v4
- [P3] §Ch4. 衔接声明 — 「fw_end 改为 Option<NonZeroU64>，不再用 0 作哨兵」只在 SelfBootParams 字段上成立：run_self_boot 调 DtbMemoryMap::new 时用 map_or(0, |v| v.get()) 把 0 哨兵送回收集器边界，riscv 侧还用运行期 expect 检查常量 KERN_PHYS_BASE。 — 收集器接口改收 Option（若属上游单元就写明边界），riscv 的值改成 const Option<NonZeroU64>。 — 依据: §Ch4. 衔接声明
- [P3] §Ch2. 四条不变量 — PageSupportError::InvalidBasePageSize 的注释仍写「or disagrees with the snapshot」，但 BootPageSupport::validate 现在只查物理地址上界非零，不再与 Paging::PAGE_SIZE 对账。 — 删掉该半句（或恢复对应检查）。 — 依据: §Ch2. 四条不变量
- [P3] §Ch2. 四条不变量 — BootWindows::push 对同一条件查两次：先 assert!(start < end)，紧接着 PhysRange::new(...).expect("…rejected by the assertion above")，而 PhysRange::new 只在 start > end 时返回 None。 — 去掉 assert，用 let Some(range) = PhysRange::new(...) else { panic!("boot identity window is empty or reversed: [0x{start:x},0x{end:x})") }; 一次判完。 — 依据: §Ch2. 四条不变量

删法: os/kernel-image/src/bootface_common.rs:fdt_table_pa/fdt_bootargs → 抽 chosen_property(fdt, name) 后两处各少 3 行重复查找，语义覆盖不减（全仓没有同名函数，也没有别的 chosen 读者）。

## Verdicts
- §02-design.v4 OK — 对照: §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — 对照: §02-design.v4, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照: §02-design.v4, fact:fact#F1, body-ch12:§1.2
- §Ch3. 决策清单 OK — 对照: §02-design.v4, fact:fact#F3, body-ch12:§2.1
- §Ch4. 衔接声明 OPEN — 依据: §Ch4. 衔接声明, §02-design.v4

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件；failures 空、freeze_failures 空
- CE-06: PASS — evidence: HugePages 4 实现、HigherHalf 3 实现 + Mock、BootWindows 3 个生产调用点、PlacementPool 2 个构造点，没有单实现单导入者仍保留的 trait
- CE-02/05/08: REPORT（表：warnings 含这三项）: CE-02 属代码正确性轴、CE-08 属测试轴，本角色不判；CE-05 的决策追溯见 Ch3 的逐项核对，无阻断发现
- 减法棘轮: 设计文档没有 SUBTRACTION-TABLE 节（它属于 design-review 的报告格式）；我按 Ch2/Ch3/Ch4 的落点清单逐项核对新增抽象，无占位行、无漏记
- [ARCH] 三处: 设计 Ch2 两行与 os/kernel/src/lib.rs 两处注释口径一致；正式文档 Ch3/Ch4 尚未撰写（第 5–6 步不适用）
- 未读懂处: 无（27 份必读全部读完，lib.rs 分 7 段读全）
- 范围疑问: NAME_SLOT=16 与 minix_boot 的 WireBootModule.name [u8; 16]、kernel globals 的 BOOT_MODULE_NAME_LEN=16 是三处独立字面量，跨单元收敛不在本轮范围
- 核对过不报: landmarks 的 Option<(&str,&str)> 是同型二元组、可 struct 化，但只影响启动日志顺序，给不出真实 A/B 风险；PageSupport 的 bool+size 两个字段都有真实消费者，不判 enum 化

SUBAGENT WORK END
