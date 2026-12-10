<!-- wf5 {"body_sha": "17562de6df3768b82f4597cc3a48d8d06fd4a2aa5ea88cadd5741f6cb1246853", "commit": "4f0b7b95486fbd0d8fe57dc868d9b5963af99035", "dispatch": "ses_wf501bootcode63design4dbebd6cc2d1", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r63-71a88e68/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r63-71a88e68/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r63", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P2] §Ch3. 决策清单 — P-5 的前缀读侧是一个「6 个单行 getter + report() 转发」家族：memmap()/reserved_regions()/platform_sources()/param_buf()/source_records() 各自只有 report() 一个生产调用点（其余是模块自测直呼），可删这 5 个 getter 并把 `&self.memmap[..self.map.map(|m| m.memmap).unwrap_or(0)]` 式的切片表达式直接写进 report()，已提交前缀语义与空表断言不变；族终态 boot_modules() 因 uefi_helpers.rs:1062 另有真实调用必须保留 — 最小修法：删 5 个 getter，在 report() 内联前缀切片，空表/前缀自测改经 report() 断言 — 依据: §Ch3. 决策清单, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）

## Verdicts

- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch2. 四条不变量 OK — §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, §Ch1. 核心抽象

## Probes

- 删法: §Ch3. 决策清单 / P-5 — 已核 BootStorage 前缀 getter 家族：5 个成员仅 report()+自测读，boot_modules() 另有 uefi_helpers.rs:1062 真实调用为族终态；FileLoader 有 2 个生产实现+Mock、FileBytes::into_owned 在 uefi_helpers.rs:925 有真实读者、RamAuthority 与 AddressDomain::Virtual 均已作者豁免，一律不重报
- 核对范围: rg 全 os/**/*.rs — Deref/DerefMut 仅见 syscall_device.rs(IoBatchBuf) 与 test_helpers.rs(测试包装)，本篇认领符号无；as_report 无命中；envelope_offsets 有 ebs_pair/ebs_map/handoff_v1_read/write 的真实读写者，不判死代码
- CE-01: PASS — evidence: 表：failures=[]、warnings=[CE-02,CE-05,CE-06,CE-08]、freeze_failures=[]，CE-01 不在失败与警告中，代码集 9 个 os/**/*.rs 文件

SUBAGENT WORK END
