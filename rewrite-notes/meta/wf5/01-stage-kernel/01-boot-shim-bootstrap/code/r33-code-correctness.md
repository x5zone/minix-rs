<!-- wf5 {"body_sha": "60a857f242dd86be3eb10779f641a8aa02a875c7fb75330f2faf01b78274686f", "commit": "635955aa75d838890c067744f5d0193e11c46473", "dispatch": "ses_wf501bootcode33codec03ab5409d594", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r33-ebb45f25/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r33-ebb45f25/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r33", "rules": "b384e408983c9ffe", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-7 的落点 getinfo_kinfo_payload 注释称「无信封时每个字段为零」，实际无信封时只有 user_sp/freepde_start/vir_kern_start 三个地址字段为零，nr_procs/nr_tasks/release/version 仍然有值（os/kernel/src/misc.rs:kinfo_payload） — 最小修法：把该句改成「三个地址派生字段为零」，并让 test_kinfo_payload_without_envelope_is_zeroed 的名字与断言对得上 — 依据: §Ch3. 决策清单, body-ch12:§2.1
- [P3] §Ch3. 决策清单 — P-5 的落点 BootStorage 在 @failure 里承诺「over-capacity or bad commit returns Err」，但 fill_map_tables/fill_modules/fill_platform/fill_param/fill_source_records 的返回类型都是 ()，超容量和重复 fill 都走 assert! panic（os/libs/minix-boot/src/boot_storage.rs:BootStorage） — 最小修法：@failure 改为「重复 fill 或超容量均为 panic」，删掉不存在的 Err 承诺 — 依据: §Ch3. 决策清单
- [P3] §Ch2. 四条不变量 — D-I4 的落点 authority_has_source_record 文档首句「Read-only view of the fields every KernelInfo validation step needs」所描述的对象已不存在，函数实际只做 input_object 比对（os/libs/minix-boot/src/kernel_info.rs:authority_has_source_record） — 最小修法：删掉该句，保留下面「Whether records contains …」一段 — 依据: §Ch2. 四条不变量, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, body-ch12:§1.2
- §Ch3. 决策清单 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：failures=[]、freeze_failures=[]、warnings=[CE-02,CE-05,CE-06,CE-08]（不含 CE-01）；代码集 9 个 os/**/*.rs 文件
- 反例: §Ch2 D-I2 取整规则 — 构造 FirmwarePrefix 记录 [0x8000_0000,0x8000_0800) 去解释 reserved 投影 [0x8000_0000,+0x1000)：records_cover_mixed 对前缀用原始范围（不向外取整），审计如实报 ReservedSpanWithoutSource（os/libs/minix-boot/src/memmap_source.rs:source_audit_does_not_widen_a_firmware_prefix_record），反例不成立。
- 回读: D-I2 的 C 对照逐条核对过 minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap：LIMIT 0xFFFFF000 截 4 GiB、起点 roundup、长度独立 rounddown；[ARCH] 括注与 C 行为一致（addr=0x1001,len=0x1000 在 C 投影 [0x2000,0x3000)，Rust 整段丢弃）。
- 结构判定: 五个位置逐条对照代码集（loader、bootface_common、misc、boot_params、boot_storage、handoff_v1、kernel_info、memmap_source、kinfo），未发现设计契约与实现矛盾；unsafe 块（run_self_boot 的 DTB 头读取、place_modules 的拷贝、loader 的物理拷贝）的 SAFETY 前提均能在调用链上找到来源。
- 未读懂处: 无（必读清单全部读毕）。

SUBAGENT WORK END
