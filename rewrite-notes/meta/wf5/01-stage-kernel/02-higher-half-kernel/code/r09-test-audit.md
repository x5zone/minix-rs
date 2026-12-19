<!-- wf5 {"body_sha": "9f00076cbe3942b1cb3c8f23bf6a3bd36f9189300b46115bd7a11ea4c5e97d45", "commit": "db30924f7cc8f51ef32810798b48e2b676b3cb84", "dispatch": "ses_wf502highecode09testa40a473927835", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r09-ff0e8380/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r09-ff0e8380/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r09", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — `BootPageSupport::validate` 的两个排序合取（`fallback.size() <= base`、`preferred.size() <= fallback.size()`）在 `MockBootArch` 的常量下不可单独触达：把任一合取改成恒假（`false`），`validate_rejects_impossible_static_configurations` 仍通过（实测两次 exit 0），即这两条防御检查可被静默删除而全套测试保持绿色。 — 最小修法：在 `page_size_tests` 里定义一个 preferred < fallback 的测试用 `BootArch`，或至少把 358–362 行现有说明扩到 fallback 合取，使删除合取会变红。 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量

变异: os/arch/src/arch/paging_ext.rs:BootPageSupport::validate — 分别删除 fallback<=base 与 preferred<=fallback 两个排序合取，validate_rejects_impossible_static_configurations 两次都 exit 0（保持绿色），证明两条排序检查没有隔离测试；已按 [P3] 记录。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, body-ch12:§2.4（全文逐项对账：J1–J4 判据、ARCH 标注、CheckedWindows 退役、CI 腿、M-1..M-11 落点均与代码/上游一致；唯一发现为 P3）
- §Ch1. 核心抽象 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.1（四时刻表与 J1–J4 的「时刻」列一一对应，Ch1 只作索引的说法成立）
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, body-ch12:§2.4, body-ch12:§2.5（J1 两组/一组、J2 4MB 向上取整与 _kern_size 不要求对齐、J3 五步次序、J4 换栈跳转均与 C 事实及代码一致；check-layout.sh 的 L3c/L4/L5/L7/L9/L10 确由 CI 的 kernel-layout-assertions 腿执行）
- §Ch3. 决策清单 OK — 依据: body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.5, fact:fact#F3（M-1..M-11 的「当前落点」逐项在代码中核实：*.ld 的 AT()、minix-elf、derive_kern_stack_top 的双调用点、resume_additive 的 Option 标签、boot_alloc 的 init/resume、Step 1 的 [ARCH] 标记）
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.2A（02/01 分工与正文范围表一致；check-layout.sh 头部 L0–L10 清单、run_all.sh 不调用它、module_gate 不收 slot 且 ModuleReject 恰四个变体，均与代码一致）

## Probes
CE-01: PASS — evidence: 表：{"failures":[],"warnings":["CE-02","CE-05","CE-06","CE-08"],"freeze_failures":[]}（CE-01 不在 warnings；no_std 边界见 os/arch/src/lib.rs:17 与 os/kernel-image/src/gates.rs:9）
CE 警告: CE-02/CE-05/CE-06/CE-08 是机械层 warning，表里没有失败详情；CE-08 属本角色轴，下方覆盖表即其裁定。
回归门范围: 本轮运行目录没有 test-scope/qemu-scope 裁决文件，qemu 侧按仓内脚本静态清点（test-kernel-image-riscv64.sh、test-kernel-image-riscv64-bootface.sh、test-riscv64-boot-full.sh 等）。
已执行变异: 9 条（R-005/R-008/R-014/R-021/R-026/R-039/R-041/R-059/R-060，全部 exit 101）＋2 条绿色探针（R-031/R-032，exit 0，见 [P3]）。所有变异已在可写副本上还原。
构建期基线: 基线 riscv64 kernel-image 构建 exit 0——所有 riscv64 构建期 const assert（R-038..R-046、R-058、R-068..R-072、R-074）都在场并通过；表中这些行的「已执行=未执行（构建期）」指未单独执行变红改动。aarch64 侧的构建期断言本轮未复跑，由 CI 的 kernel-image-cross-build 腿执行。
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=test_mock_huge_pages_capability（MockPaging::HUGE_PAGE_SIZES == [GIB_1, MIB_2]）；变红改动=MockPaging 列表删 MIB_2；已执行=未执行（静态；本轮执行 9 条见上）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（preferred().size() == GIB_1）；变红改动=MockPaging::HUGE_PAGE_SIZE GIB_1→MIB_2；已执行=exit 101（R-021 同一变异，该测试失败）；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=detect_reports_the_mock_platform_facts（fallback().size() == MIB_2）；变红改动=MockPaging::FALLBACK_HUGE_PAGE_SIZE MIB_2→KIB_4；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（wrong_base → Err(InvalidBasePageSize)）；变红改动=删 `if self.base_page_size != base` 臂；已执行=未执行（静态；同测试其它臂已由 R-005 变异证明可达）；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（zero_limit → Err(InvalidPhysAddrLimit)）；变红改动=if self.phys_addr_limit == 0 → if false；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（tiny_fallback → Err(InvalidFallback)）；变红改动=删整个 fallback 校验块；已执行=未执行（静态；R-032/R-033 同断言）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（swapped → Err(InvalidPreferred)）；变红改动=删 `preferred.size() != HUGE_PAGE_SIZE` 合取；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（KIB_4.bytes() == 4096）；变红改动=KIB_4 4096→2048；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（MIB_2 == 1<<21）；变红改动=MIB_2 → 1<<20；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values（GIB_1 == 1<<30）；变红改动=GIB_1 → 1<<29；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（try_from_bytes(0) == None）；变红改动=对 0 特判返回 Some；已执行=未执行（静态：0 非二次幂，R-014 变异不触及该断言）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=construction_rejects…（try_from_bytes(2048) == None）；变红改动=同上；已执行=exit 101（R-014 同一变异）；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects…（try_from_bytes(3000) == None）；变红改动=对 3000 返回 Some；已执行=未执行（静态：3000 非二次幂，R-014 变异不触及该断言）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes（4095/6144/2048 → None）；变红改动=if bytes >= 4096 && … → if bytes.is_power_of_two()；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction_rejects…（try_from_bytes(6144) == None）；变红改动=对 6144 返回 Some；已执行=未执行（静态：6144 非二次幂，R-014 变异不触及该断言）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction_rejects…（try_from_bytes(4096) == Some(KIB_4)）；变红改动=合法下限 4096→8192；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=construction_rejects…（try_from_bytes(8192) == Some(PageSize(8192))）；变红改动=返回 KIB_4 替身；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts（detect::<MockBootArch>().unwrap()）；变红改动=让 detect 跳过 validate；已执行=exit 101（R-021 同一变异在该测试内先失败）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=detect_reports…（base_page_size() == KIB_4）；变红改动=MockPaging::PAGE_SIZE 4096→8192；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports…（phys_addr_limit() == 1<<52）；变红改动=MockPaging 上限 1<<52→1<<48；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports…（preferred().size() == GIB_1 且 supported()）；变红改动=MockPaging::HUGE_PAGE_SIZE GIB_1→MIB_2；已执行=exit 101（测试在 R-018 的 unwrap 处先失败，未到达本断言）；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports…（preferred().supported()）；变红改动=supports_huge_page(GIB_1) 恒 false；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports…（fallback().size() == MIB_2 且 supported()）；变红改动=MockPaging::FALLBACK MIB_2→GIB_1；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports…（fallback().supported()）；变红改动=supports_huge_page(MIB_2) 恒 false；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_reports…（validate() == Ok(())）；变红改动=validate 恒 Err；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit（result.err() == Some(InvalidPhysAddrLimit)）；变红改动=detect 的 map_err 改 unwrap_or(1<<52)；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations（zero_limit.validate() 断言开始）；变红改动=删零上限臂；已执行=exit 101（R-005 同一变异）；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=validate_rejects…（Err(InvalidPhysAddrLimit)）；变红改动=同 R-027；已执行=exit 101（R-005 同一变异）；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects…（wrong_base.validate() 断言开始）；变红改动=删 base 不等臂；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects…（Err(InvalidBasePageSize)）；变红改动=同 R-029；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=validate_rejects…（swapped → Err(InvalidPreferred)）；变红改动=删 `preferred.size() <= fallback.size()`；已执行=exit 0（保持绿色，见 [P3]）；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=validate_rejects…（tiny_fallback.validate() 断言开始）；变红改动=删 `fallback.size() <= base`；已执行=exit 0（保持绿色，见 [P3]）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=validate_rejects…（Err(InvalidFallback)）；变红改动=同 R-032；已执行=exit 0（同 R-032 变异）；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating（try_from_usize(size.bytes()) == Some(size)）；变红改动=try_from_usize 改为截断返回；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=usize_round_trip…（try_as_usize() == Some(bytes)）；变红改动=try_as_usize 恒 Some 不检查宽度；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=usize_round_trip…（try_from_usize(0) == None）；变红改动=去掉 4096 下限；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-037；后果=B；可达=host；现有测试=arch_signal_audit::sc_magic_matches_c_ground_truth（SC_MAGIC 0xc0ffee1、MF_CONTEXT_SET 0x4000）＋ signal_context 单测（MF_FPU_INITIALIZED 0x1000、X86_FLAGS_USER 0x0CD7）；变红改动=SC_MAGIC 改值；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-038；后果=B；可达=qemu；现有测试=编译期 const assert（riscv64：PLIC_MAX_HARTS == minix_types::MAX_CPUS）；变红改动=PLIC_MAX_HARTS 32→16；已执行=exit 101（riscv64 kernel-image 构建，见 R-039）；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=qemu；现有测试=编译期 const assert "PLIC window must track the kernel's SMP limit"；变红改动=PLIC_MAX_HARTS 32→16；已执行=exit 101（error[E0080]）；verdict=OK
- 覆盖表: 条目=R-040；后果=B；可达=qemu；现有测试=编译期 const assert（PLIC_RESOURCE_LEN == 0x24_0000）；变红改动=PLIC_MAX_HARTS 32→16；已执行=exit 101（同次构建，见 R-041）；verdict=OK
- 覆盖表: 条目=R-041；后果=A；可达=qemu；现有测试=编译期 const assert "assertion failed: PLIC_RESOURCE_LEN == 0x24_0000"；变红改动=PLIC_MAX_HARTS 32→16；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-042；后果=B；可达=qemu；现有测试=编译期 const assert（PLIC_WINDOW_LEN == 0x40_0000 及 multiple_of/≤0x60_0000）；变红改动=去掉 2MiB 向上取整；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-043；后果=A；可达=qemu；现有测试=编译期 const assert（is_multiple_of(0x20_0000)）；变红改动=同 R-042；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=qemu；现有测试=编译期 const assert（≤ 0x60_0000）；变红改动=窗口改 0x80_0000；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-045；后果=A；可达=qemu；现有测试=编译期 const assert（== 0x40_0000）；变红改动=同 R-042；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=qemu；现有测试=编译期 const assert（窗口覆盖最后一个 S-mode context 末页）；变红改动=MAX_CPUS 提到 64（会被 R-039 先拦，说明它是二道防线）；已执行=未执行（静态）；verdict=OK
- 覆盖表: 条目=R-047；后果=A；可达=host+qemu；现有测试=编译期类型对拍（trap_dispatch.rs:60 在 host mock 形态下调用 no-op 签名）；变红改动=参数类型改 &mut ()；已执行=未执行（编译期）；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=host+qemu；现有测试=同 R-047；变红改动=同 R-047；已执行=未执行（编译期）；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=qemu；现有测试=test-user-trap / test-paging-faultloop（x86_64 生产 trap 体）；变红改动=交换 trap/syscall 两个参数；已执行=未执行（qemu 需真机腿）；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=qemu；现有测试=同 R-049；变红改动=同 R-049；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=qemu；现有测试=test-timer-irq-aarch64（aarch64 生产 trap 体）；变红改动=返回值类型 u64→()；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=同 R-051；变红改动=同 R-051；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=host+qemu；现有测试=host no-op 编译；真实分支由 test-smp-aps-aarch64 / test-smp-aps-riscv64 覆盖；变红改动=删 no-op 定义；已执行=未执行（静态/qemu）；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu；现有测试=trap_stub 的 "park before register_resched_entry()" 调试断言 + test-smp-aps-*；变红改动=不注册 thunk；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=同 R-054；变红改动=同 R-054；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=qemu；现有测试=test-user-trap / test-smp-aps-riscv64（riscv64 生产 trap 体）；变红改动=交换 kernel/user 两参数；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=同 R-056；变红改动=同 R-056；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=编译期 const assert（NR_BOOT_MODULES == 12）；变红触发=NR_BOOT_MODULES 12→13；已执行=未执行（riscv64 构建期）；verdict=OK
- 覆盖表: 条目=R-059；后果=B；可达=host；现有测试=kern_size_literals_in_both_bootfaces_are_pinned（include_str! 断言字面量）；变红改动=bootface.rs KERN_SIZE 0x40_0000→0x50_0000；已执行=exit 101；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=编译期 const assert "KERN_SIZE must stay at 4MiB"；变红改动=同 R-059；已执行=exit 101（riscv64 构建，error[E0080]）；verdict=OK
- 覆盖表: 条目=R-061；后果=B；可达=host；现有测试=kern_size_literals_in_both_bootfaces_are_pinned（对 bootface_a64.rs 做同一 contains 检查）；变红改动=bootface_a64.rs KERN_SIZE 改值；已执行=未执行（静态：同测试逐文件检查）；verdict=OK
- 覆盖表: 条目=R-062；后果=A；可达=qemu；现有测试=编译期 const assert "KERN_SIZE must stay at 4MiB"；变红改动=同 R-061；已执行=未执行（aarch64 构建期）；verdict=OK
- 覆盖表: 条目=R-063；后果=B；可达=qemu；现有测试=编译期 const assert "BUMP_SIZE must stay at 32MiB"；变红改动=BUMP_SIZE 0x0200_0000→0x0100_0000；已执行=未执行（aarch64 构建期）；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=qemu；现有测试=编译期 const assert（BUMP_BASE % BUMP_PAGE_SIZE == 0）；变红改动=BUMP_BASE 改非对齐值；已执行=未执行（构建期）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=qemu；现有测试=编译期 const assert（BUMP_SIZE % BUMP_PAGE_SIZE == 0）；变红改动=BUMP_SIZE 改非对齐值；已执行=未执行（构建期）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=编译期 const assert（BUMP_SIZE == 0x0200_0000）；变红改动=同 R-063；已执行=未执行（构建期）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=qemu；现有测试=编译期 const assert（KERN_PHYS_BASE + KERN_SIZE <= BUMP_BASE）；变红改动=BUMP_BASE 下移到 0x4000_0000；已执行=未执行（构建期）；verdict=OK
- 覆盖表: 条目=R-068；后果=A；可达=qemu；现有测试=编译期 const assert（size_of::\<BootStorage>() <= 16 KiB）；变红改动=BootStorage 容量翻倍；已执行=未执行（构建期）；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=qemu；现有测试=编译期 const assert（WIRE_MODULE_CAP >= NR_BOOT_MODULES）＋ os/kernel/src/globals.rs 的相等断言；变红改动=WIRE_MODULE_CAP 降到 8；已执行=未执行（构建期）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=qemu；现有测试=编译期 const 块（MODULE_NAMES 每名 < NAME_SLOT）；变红改动=某模块名加长到 16 字节；已执行=未执行（构建期）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=qemu；现有测试=编译期 const 块（NAME_POOL 与 MODULE_NAMES 逐字节相等）；变红改动=NAME_POOL 手工换序；已执行=未执行（构建期）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=qemu；现有测试=编译期 const 块（槽位 NUL 结尾）；变红改动=name_slot 不补 NUL；已执行=未执行（构建期）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh 的 bad_sig_case 负例（坏 magic 必须在解引用前 halt）；变红改动=table_magic_ok 恒 true；已执行=未执行（qemu 腿）；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=qemu；现有测试=编译期 const 块（want.len() < NAME_SLOT）；变红改动=模块名超长；已执行=未执行（构建期）；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=qemu；现有测试=module_dest_ok 的宿主测试 module_dest_gate_rejects_kernel_overlap_and_overflow ＋ test-riscv64-boot-full.sh 的模块装入；变红改动=assert 传入错误的 kern 范围；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=qemu；现有测试=test-riscv64-boot-full.sh（12 真模块经 copy_nonoverlapping 装入 bump 页并被后续进程执行）；变红改动=源/目的交换；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=qemu；现有测试=同 R-076；变红改动=清零长度 pages*4096-len 改 len；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=qemu；现有测试=同 R-076（模块名池落盘）；变红改动=名字长度 n 改 NAME_SLOT；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64.sh（DTB 头 40 字节边界）＋ dtb_bounded 宿主测试；变红改动=40→0x1000；已执行=未执行（qemu）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=qemu；现有测试=同 R-079（整块 fdt_total 读取）；变红改动=用头长度代替 fdt_total；已执行=未执行（qemu）；verdict=OK

SUBAGENT WORK END
