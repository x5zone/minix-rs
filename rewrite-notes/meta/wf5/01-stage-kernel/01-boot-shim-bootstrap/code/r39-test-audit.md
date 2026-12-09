<!-- wf5 {"body_sha": "d66c414ebe641897888d5d4a6ef075a0a019348e090a6e1be2996445f8a3cef6", "commit": "7983aa0c94971fcb37e2ea40d80f9c6f8744c1c9", "dispatch": "ses_wf501bootcode39testa44b4ee553daa", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r39-fd72351b/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r39-fd72351b/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r39", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch2. 四条不变量 — 完备性：跨表 merge-walk 的相接边界没有测试，[validate_view](os/libs/minix-boot/src/kernel_info.rs) 的 `m_end <= view.reserved_regions[ri].base.0` 改坏为 `<` 后 `cargo test -p minix-boot` 仍 250 passed、`cargo test -p minix-kernel --features mock` 仍 877 passed；而合法的相接布局 memmap=[0x1000,+0x1000)、reserved=[0x2000,+0x1000)（半开区间不共享任何页）在该变异下 panic「memmap[0] ([0x1000,+0x1000)) overlaps reserved_regions[0] ([0x2000,+0x1000)) — producer bug」。最小修法：在 kernel_info.rs 的 tests 里加一条 `validate_before_tables` 正例，两表各一段且恰好相接。依据: §Ch2. 四条不变量, §Ch1. 核心抽象
- [P2] §Ch2. 四条不变量 — 完备性：[DtbMemoryMap::collect_owned](os/libs/minix-boot/src/memmap_source.rs) 返回前对 free/reserved 排序（注释写明 DT spec 不保证 /memory 升序、校验入口要求升序），但没有乱序 /memory 输入的测试；把两处排序键从 `r.base.0` 改坏为常量 0 后 `cargo test -p minix-boot` 仍 250 passed，而 /memory@9000_0000 排在 /memory@8000_0000 之前的合法 DTB 会得到乱序表，在 validate 处以「not ascending by base」拒绝启动。最小修法：加一个 memory_regs 降序的 `build_fdt` 用例，断言 `free()`/`reserved()` 升序。依据: §Ch2. 四条不变量
- [P3] §Ch2. 四条不变量 — 完备性：[authority_has_source_record](os/libs/minix-boot/src/kernel_info.rs) 的单测只喂单一 input 的列表；把 `iter().any(...)` 改坏为 `first().is_some_and(...)` 后该测试仍 1 passed。混合来源列表里权威记录不在首位时函数会错答 false。最小修法：加 `[dtb_record, uefi_record]` 混合列表，断言 UEFI 与 DTB 都为 true。依据: §Ch2. 四条不变量
- [P3] §Ch2. 四条不变量 — 完备性：[audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs) 的 `is_reservation_record` 把 MrbEntry/UefiExcluded 排除在 reserved 解释之外，但没有反例测试；把 MrbEntry 改坏为 true 后 `cargo test -p minix-boot` 仍 250 passed。最小修法：加一条 reserved span 只被 MrbEntry 记录覆盖时返回 `ReservedSpanWithoutSource` 的用例。依据: §Ch2. 四条不变量
- [P3] §Ch3. 决策清单 — 完备性：[fill_at_exact_capacity_is_accepted](os/libs/minix-boot/src/boot_storage.rs) 只覆盖 modules/memmap/reserved；把 fill_param 的 `written <= PARAM_BUF_CAP` 改坏为 `<` 后 `cargo test -p minix-boot` 仍 250 passed，而 [normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 满载时正好返回 PARAM_BUF_CAP=1024，正常启动会 panic。最小修法：把 param（以及已有 40 可达证据的 source_records）的恰好容量正例补进同一测试。依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, fact:fact#F1
- §Ch1. 核心抽象 OK — 依据: fact:fact#F1, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 RESOLVED — F-4ce1fd10894f — "同一输入投影为空、整段丢弃（不把未声明的页交给分配器）"
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量（跨表 merge-walk 相接边界与收集器输出排序两处变异存活，两条 P2 见 Findings）
- §Ch3. 决策清单 RESOLVED — F-cd42dbcbc3f8 — "GET_KINFO 载荷收窄为五个有 Rust 读者字段（user_sp、nr_procs、nr_tasks、release、version）"
- §Ch3. 决策清单 RESOLVED — F-e1ca32a19ab8 — "每族二次 fill 运行期拒绝；字段私有，`report()` 只读已提交前缀"
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, fact:fact#F4

## Probes
- CE-01: PASS — evidence: 表：failures=[]、freeze_failures=[]（warnings 仅 CE-02/CE-05/CE-06/CE-08）
- 变异: [push_span](os/libs/minix-boot/src/memmap_source.rs) 的 `aligned_end <= aligned_start` 改坏为 `<` → cargo test -p minix-boot → exit 1（红：dtb_unaligned_memory_range_without_a_whole_page_projects_to_nothing 失败）
- 变异: [BootStorage::fill_modules](os/libs/minix-boot/src/boot_storage.rs) 的 `written <= WIRE_MODULE_CAP` 改坏为 `<` → cargo test -p minix-boot → exit 1（红：fill_at_exact_capacity_is_accepted 失败）
- 变异: [getinfo_kinfo](os/kernel/src/misc.rs) 的 `kinfo_payload(kernel_virt_base_from(crate::kernel_info()))` 改坏为 `kinfo_payload(None)` → cargo test -p minix-kernel --features mock test_getinfo_kinfo_reads_the_stored_kernel_image → exit 1（红：0 != 0xffff_8000_0000_0000）
- 变异: [validate_view](os/libs/minix-boot/src/kernel_info.rs) 的 `m_end <= reserved[ri].base` 改坏为 `<` → cargo test -p minix-boot → exit 0（存活，250 passed；临时正例 memmap=[0x1000,+0x1000)、reserved=[0x2000,+0x1000) 在该变异下 panic overlaps reserved_regions）
- 变异: [DtbMemoryMap::collect_owned](os/libs/minix-boot/src/memmap_source.rs) 的两处排序键从 `r.base.0` 改坏为常量 0 → cargo test -p minix-boot → exit 0（存活，250 passed）
- 变异: [authority_has_source_record](os/libs/minix-boot/src/kernel_info.rs) 的 `iter().any(...)` 改坏为 `first().is_some_and(...)` → cargo test -p minix-boot authority_binding → exit 0（存活，1 passed）
- 变异: [audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs) 的 `is_reservation_record` 把 MrbEntry 从 false 改坏为 true → cargo test -p minix-boot → exit 0（存活，250 passed）
- 变异: [BootStorage::fill_param](os/libs/minix-boot/src/boot_storage.rs) 的 `written <= PARAM_BUF_CAP` 改坏为 `<` → cargo test -p minix-boot → exit 0（存活，250 passed）
- 还原: 所有变异已还原，审计副本与仓库逐文件一致

SUBAGENT WORK END
