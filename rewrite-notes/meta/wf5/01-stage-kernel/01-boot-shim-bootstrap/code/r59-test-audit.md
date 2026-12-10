<!-- wf5 {"body_sha": "6b8828bb4b53632e154329a01ebe468839aabbaae3dfe0932b77ad131799986f", "commit": "5405056b57c0e21abe013b0089ddb8c53d80f831", "dispatch": "ses_wf501bootcode59testa29f9afc03550", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r59-9d77b5d4/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r59-9d77b5d4/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r59", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — body-ch12:§1, body-ch12:§1.1, body-ch12:§1.3, fact:fact#F1
- §Ch2. 四条不变量 OK — body-ch12:§1.2, body-ch12:§2.0, body-ch12:§2.1, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — §Ch3. 决策清单, fact:fact#F1, fact:fact#F5
- §Ch3. 决策清单 RESOLVED — F-d1d1077dc153 — "GET_KINFO 载荷收窄为五个有 Rust 读者字段（user_sp、nr_procs、nr_tasks、release、version）+ 显式 4 B _padding 尾部对齐填充并保证零值，共 32 B"

## Probes
- CE-01: PASS — evidence: 表：CE-01（failures=[], freeze_failures=[], warnings=[CE-02, CE-05, CE-06, CE-08]；代码集 9 个 os/**/*.rs）
- 变异: [getinfo_kinfo](os/kernel/src/misc.rs) 改 `let info = kinfo_payload();` → `let info = KinfoStruct::default();` → `cargo test --target-dir ../target -p minix-kernel --features mock --lib kinfo` → exit 101（红）：`test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck` 的 LAST_STRUCT_COPY 断言 left=全 32 字节零、right=真实 kinfo_payload 字节；已还原
- 回读: 必读 20 文件全部从头到尾读完；修复落点为 [copy_struct_to_caller](os/kernel/src/misc.rs) 的 `#[cfg(test)]` 记录槽 + [test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck](os/kernel/src/misc.rs) 的记录字节断言
- 覆盖表: 条目=[getinfo_kinfo](os/kernel/src/misc.rs) 载荷接线；后果=A；可达=host；现有测试=test_dispatch_getinfo_kinfo_wired_to_data_copy_vmcheck；变红改动=`kinfo_payload()` 改 `KinfoStruct::default()`；verdict=OK
- 覆盖表: 条目=[kinfo_payload](os/kernel/src/misc.rs) 字段映射；后果=A；可达=host；现有测试=test_kinfo_payload_field_mapping；变红改动=交换 NR_PROCS/NR_TASKS 或 _padding 非零；verdict=OK
- 覆盖表: 条目=[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 32B 布局与 4B padding；后果=B；可达=host；现有测试=test_kinfo_layout_frozen；变红改动=移动 release 偏移或改 size 断言；verdict=OK
- 覆盖表: 条目=[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 容量上限与重复键；后果=B；可达=host；现有测试=caps_the_output_at_the_smaller_of_out_len_and_param_cap, first_duplicate_key_wins；变红改动=删 `.min(PARAM_BUF_CAP)`；verdict=OK
- 覆盖表: 条目=[BootStorage](os/libs/minix-boot/src/boot_storage.rs) fill_* 一次性提交与容量；后果=C；可达=host；现有测试=fill_modules_twice_is_refused, fill_map_tables_past_reserved_capacity_panics；变红改动=删 `assert!(self.modules_len.is_none(), ...)`；verdict=OK
- 覆盖表: 条目=[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) WIRE_* 容量/偏移常量；后果=B；可达=host；现有测试=arena_partition_arithmetic_matches_the_design, wire_tag_constants_are_pinned；变红改动=改 WIRE_RESERVED_CAP=255；verdict=OK
- 覆盖表: 条目=[WireSourceRecord::decode](os/libs/minix-boot/src/handoff_v1.rs) 非规范 wire 拒绝；后果=C；可达=host；现有测试=wire_source_decode_rejects_noncanonical_images；变红改动=删 `if self.end_hi > 1 { return None; }`；verdict=OK
- 覆盖表: 条目=[KernelInfo::validate_view](os/libs/minix-boot/src/kernel_info.rs) 布局/覆盖/权威门禁；后果=A；可达=host；现有测试=test_validate_rejects_* 系列, authority_has_source_record 断言；变红改动=删 memmap 非空或权威比对断言；verdict=OK
- 覆盖表: 条目=[audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs) 权威输入过滤；后果=A；可达=host；现有测试=uefi_projection_cannot_be_covered_by_a_dtb_memory_record, reserved_projection_is_also_authority_filtered；变红改动=删 `authority.is_none_or(...)` 过滤；verdict=OK
- 覆盖表: 条目=[load_kernel_with_loader_gated](os/boot-shim/src/loader.rs) gate 在写段之前；后果=A；可达=host；现有测试=gated_loader_runs_gate_before_any_segment_write；变红改动=把 layout_gate 移到 load_segments 之后；verdict=OK
- 覆盖表: 条目=[run_self_boot](os/kernel-image/src/bootface_common.rs) 直核发送门禁；后果=A；可达=qemu；现有测试=os/qemu-tests 引导冒烟（本 bin test=false，宿主不可达）；变红改动=去掉 validate_requiring_sources；verdict=存疑
- 结构判定: 五个位置逐一给 verdict；§Ch3 只有 RESOLVED 行，未另写 OK/OPEN； Findings 零发现

SUBAGENT WORK END