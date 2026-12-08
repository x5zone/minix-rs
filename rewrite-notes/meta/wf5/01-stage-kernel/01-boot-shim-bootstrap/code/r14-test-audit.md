<!-- wf5 {"body_sha": "d8f1cf9e9275dae7b75e7e76128d88f5628dcb44a5bfe186cbf638cdae13e5e3", "commit": "1986ea0552119cdd186025b1a21fe31cf933dcca", "dispatch": "ses_wf501bootcode14testa24d31eac50bb", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r14-d46e69f5/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r14-d46e69f5/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r14", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch1. 核心抽象 — 失败路径（F-552c49d42475 仍成立）：[load_kernel_with_loader_gated](os/boot-shim/src/loader.rs) 新增的 `gated_loader_rejects_entry_not_equal_to_first_load_vma` 只钉住 entry 断言（gate 未跑）；把 `layout_gate` 移到 `load_segments_into_phys_memory` 之后，`cargo test -p boot-shim --features test-all --lib` 仍 146 项全绿（exit 0），U-Boot shim 的 bump pool 会先被内核 LMA 拷贝覆盖、再被拒绝。最小修法：用 `p_paddr` 指向真实分配的 ELF 与记录调用的 gate 写一条宿主测试，在 gate 内断言目标缓冲仍是哨兵值，并断言 entry 不等时 panic。依据: §Ch1. 核心抽象
- [P1] §Ch2. 四条不变量 — 完备性（F-4447412e0030 的第三项仍成立）：[KernelInfo::validate](os/libs/minix-boot/src/kernel_info.rs) 的跨表合并遍历只测了 memmap 在前和两表重叠，reserved 位于 memmap 之下的前移分支（`r_end <= memmap[mi].base`）没有正例；把该条件改成恒假后 `cargo test -p minix-boot --lib` 仍 225 项全绿（exit 0），而合法形状 reserved=[0x8000_0000,0x8020_0000)、memmap=[0x8020_0000,0x2000) 会误 panic（已用临时探针验证：真代码通过、变异后失败）。最小修法：补一条两表相接口的 reserved 低于 memmap 的 validate 正例。依据: §Ch2. 四条不变量
- [P2] §Ch1. 核心抽象 — 失败路径：[load_boot_modules_into](os/boot-shim/src/loader.rs) 的两条 panic 路径零测试：槽位数组过短的 assert 与 `alloc_pages` 返回 None 的 OOM panic（uefi_helpers 的 `alloc_module_pages` 在分配失败或越过 DM 上界时确实返回 None）；把 OOM 的 `unwrap_or_else(panic)` 改成 `unwrap_or(0)`、或删掉槽位 assert，boot-shim 测试仍全绿。最小修法：两条 catch_unwind 测试，一条传短槽数组、一条传恒 None 的分配器并断言 panic 文案。依据: §Ch1. 核心抽象
- [P3] §Ch1. 核心抽象 — 冗余/无效空转：memmap_source 的 `dtb_collect_and_collect_with_sources_agree` 两边都调用同一个 `DtbMemoryMap::collect_owned`（当前只有这一个入口），比较的是同一函数两次运行的确定性，与 `collect_owned_is_repeatable_for_the_same_input` 重复，注释声称的「两个入口一致」并不存在第二个入口。最小修法：删掉该测试，或改成真正对照 `free()`/`reserved()` 与 `sources()` 两个视图。依据: §Ch1. 核心抽象
- [P3] §Ch2. 四条不变量 — 测试自身正确性：handoff_v1 的标签常量数值没有被逐条钉住；把 `KIND_MRB_ENTRY` 与 `KIND_RESERVED_NO_MAP` 的值对调（encode/decode 同步使用常量，round-trip 仍自洽），`cargo test -p minix-boot --lib` 仍 225 项全绿（exit 0），旧发送端的 wire 记录会被误读。最小修法：在 round-trip 表驱动测试里逐条断言每个 kind/origin 标签的协议数值。依据: §Ch2. 四条不变量
- [P3] §Ch3. 决策清单 — 测试自身正确性：boot_params 的 `caps_the_output_at_the_smaller_of_out_len_and_param_cap` 只传了 ≤1024 的缓冲，注释声称删掉 `.min(PARAM_BUF_CAP)` 会被抓，但删掉后 `cargo test -p minix-boot --lib` 仍 225 项全绿（exit 0）；`out.len() > 1024` 时上限失效的行为没有用例钉住。最小修法：补一条 2048 字节缓冲的用例，断言 `stats.bytes <= PARAM_BUF_CAP`。依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明、body-ch12:§1.2
- §Ch1. 核心抽象 OPEN — F-552c49d42475
- §Ch2. 四条不变量 OPEN — F-4447412e0030
- §Ch2. 四条不变量 RESOLVED — F-bada48ddbc5e — "固定宽度 plain round-trip 守卫测试"
- §Ch3. 决策清单 OK — 对照 §01-design.v4、§Ch1. 核心抽象、body-ch12:§1.3
- §Ch4. 衔接声明 OK — 对照 §01-design.v4、§Ch2. 四条不变量、fact:fact#F1

## Probes
- CE-01: PASS — evidence: 表：failures: []（CE-01 不在 warnings）
- 变异: §Ch2 四条不变量（[KernelInfo::validate](os/libs/minix-boot/src/kernel_info.rs)）— reserved 低于 memmap 的合并分支无正例：关闭该分支后 minix-boot 225 项全绿，合法启动形状（reserved 固件前缀与 free 表首项相接）会在 validate 里误 panic。
- 变异演练: [KernelInfo::validate](os/libs/minix-boot/src/kernel_info.rs) 把 windows(2) 两表循环收窄为只查 memmap → cargo test -p minix-boot --lib → exit 1（红：test_validate_rejects_unordered_reserved、test_validate_rejects_overlapping_reserved）
- 变异演练: [KernelInfo::validate](os/libs/minix-boot/src/kernel_info.rs) 把跨表合并的 reserved 前移条件改为恒假 → cargo test -p minix-boot --lib → exit 0（绿，变异存活）
- 变异演练: [load_kernel_with_loader_gated](os/boot-shim/src/loader.rs) 把 layout_gate 移到 load_segments_into_phys_memory 之后 → cargo test -p boot-shim --features test-all --lib → exit 0（绿，变异存活）
- 变异演练: [WireSourceRecord::encode](os/libs/minix-boot/src/handoff_v1.rs) 把 MrbEntry 的 kind 标签改成 KIND_FIRMWARE_PREFIX → cargo test -p minix-boot --lib → exit 1（红：every_source_kind_and_origin_round_trips）
- 读全: 必读 20 份全部读完（含 loader.rs 1405 行、kernel_info.rs 1354 行、misc.rs 5003 行、memmap_source.rs 3579 行）；基线 minix-boot 225 项、boot-shim 146 项、minix-kernel misc::tests 71 项全绿。

SUBAGENT WORK END
