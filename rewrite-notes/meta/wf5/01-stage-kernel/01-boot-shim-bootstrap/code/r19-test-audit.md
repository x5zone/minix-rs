<!-- wf5 {"body_sha": "e244ee7c87f4948c2b1244e7577b8c14dba60ec311b9a0ff21dbef9079354d58", "commit": "c9ff935daf7be0bca8e3e48758158b359d8b7c1f", "dispatch": "ses_wf501bootcode19testac57359953b20", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r19-e1703bf9/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r19-e1703bf9/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r19", "rules": "923163dadd81fa89", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch2. 四条不变量 — D-I2 的 reserved 侧取整与覆盖没有测试反例：把 [declared_page_range](os/libs/minix-boot/src/memmap_source.rs) 的起点页对齐去掉，或把 [records_cover_page_rounded](os/libs/minix-boot/src/memmap_source.rs) 改成只检查投影起点，`cargo test -p minix-boot` 都是 236 passed（变异存活）；在变异下，未对齐的 `/reserved-memory` 区间会被投影丢页，只覆盖前段的保留来源会被放行，原 finding 的最小修法中「reserved 侧再补一条部分覆盖反例」也未落地。 — 在 `memmap_source::tests` 增加 `dtb_unaligned_reserved_range_projects_outward`（`/memory` 0x8000_0000+0x1_0000，`/reserved-memory` 子项 0x8000_4800+0x800，断言 reserved 为 0x8000_4000+0x1000、free 为 0x8000_0000+0x4000 与 0x8000_5000+0xb000）与 `source_audit_rejects_a_partially_covered_reserved_span`（reserved 0x8000_0000+0x2000，单条 ReservedOrdinary 记录 0x8000_0000+0x1000，断言 `Err(ReservedSpanWithoutSource)`）。 — 依据: §Ch2. 四条不变量, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）
- [P3] §Ch2. 四条不变量 — `dtb_source_records_cover_every_projected_span` 的注释声称检查“every RAM byte”，断言只检查每个投影 span 的起点；整段覆盖其实由 `dtb_collect_and_collect_with_sources_agree` 承担，这里留下的是过宽的测试自述。 — 把注释收窄为“每个投影 span 的起点被某条记录覆盖”，或把该测试的断言改成整段检查。 — 依据: §Ch2. 四条不变量

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch2. 四条不变量 OPEN — F-4de498aee1cc
- §Ch3. 决策清单 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量

## Probes
- 变异演练: [records_cover](os/libs/minix-boot/src/memmap_source.rs) 改为只检查投影起点 → cargo test -p minix-boot → exit 101（红），source_audit_rejects_a_partially_covered_free_span 失败
- 变异演练: [is_reservation_record](os/libs/minix-boot/src/memmap_source.rs) 把 ReservedNoMap 并入保留来源 → cargo test -p minix-boot → exit 101（红），source_audit_rejects_a_no_map_record_as_reserved_source 失败
- 变异: [declared_page_range](os/libs/minix-boot/src/memmap_source.rs) 去掉起点页对齐 → cargo test -p minix-boot → 236 passed（存活），未对齐保留区间被投影丢页
- 变异: [records_cover_page_rounded](os/libs/minix-boot/src/memmap_source.rs) 改为只检查投影起点 → cargo test -p minix-boot → 236 passed（存活），保留区间部分覆盖被放行
- 回读: 基线 cargo test -p minix-boot 为 236 passed；cargo test -p minix-kernel --features mock --test store_before_alloc_pin 为 1 passed
- CE-01: PASS — evidence: 表：failures []（引擎机械层预检，代码集 9 个 os/**/*.rs 文件）
- CE-08: REPORT — evidence: 表：CE-08 REPORT；本轮变异演练见上

SUBAGENT WORK END
