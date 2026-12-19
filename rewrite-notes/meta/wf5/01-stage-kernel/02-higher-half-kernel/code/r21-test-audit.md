<!-- wf5 {"body_sha": "39dc0850748d897ca6629d91dffc75c15bd7a1ce159f171cf36850cbcfc5d686", "commit": "dfc947a1fcc95125055b85599febe24e17d7dbe3", "dispatch": "ses_wf502highecode21testac8bd5e8da53b", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r21-8d42376c/inputs/body-ch12-978f71b7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r21-8d42376c/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r21", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
变异: 在本轮 audit/os 副本上复跑 6 条宿主变异语料（default split_huge 的 Err(NotSupported)→Ok(false)；KIB_4 字节值 4096→2048；try_from_bytes 4096 下界 >=→>；MockPaging phys_addr_limit 1<<52→1<<48；bootface_a64 的 BUMP_SIZE 字面量 0x0200_0000→0x0100_0000；bootface_common 的 KERN_SIZE 字面量 0x40_0000→0x20_0000），六条均以 exit 101 变红并已还原；核对范围为 13 个代码集文件的全部宿主测试、编译期断言与 02-qemu-scope 裁决的 6 条 qemu 门。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1.1, body-ch12:§2.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch1. 核心抽象 OK — 对照: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量, body-ch12:§1, body-ch12:§1.1, body-ch12:§1.2, body-ch12:§1.3
- §Ch2. 四条不变量 OK — 对照: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量, §Ch4. 衔接声明, fact:fact#F3, fact:fact#F4, body-ch12:§1.2, body-ch12:§1.4, body-ch12:§2.8
- §Ch3. 决策清单 OK — 对照: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch3. 决策清单, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.7
- §Ch4. 衔接声明 OK — 对照: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch4. 衔接声明, §Ch2. 四条不变量, fact:pre, body-ch12:§1.3, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：failures=[], freeze_failures=[]（代码集 13 个 os/**/*.rs；warnings 仅 CE-02/CE-05/CE-06/CE-08 REPORT 项）
- 覆盖表: 条目=R-001；后果=B；可达=host；现有测试=paging::tests::test_mock_huge_pages_capability 断言 HUGE_PAGE_SIZES==[GIB_1,MIB_2]；变红改动=HUGE_PAGE_SIZES 删去 MIB_2 元素；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-002；后果=B；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts 断言 preferred().size()==GIB_1 且 validate()==Ok；变红改动=HUGE_PAGE_SIZE 改 MIB_2；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-003；后果=B；可达=host；现有测试=page_size_tests::detect_reports_the_mock_platform_facts 断言 fallback().size()==MIB_2；变红改动=FALLBACK_HUGE_PAGE_SIZE 改 GIB_1；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-004；后果=A；可达=qemu；现有测试=arch::boot::tests::load_vm_elf_* 与 test-shim-bootmarks-x86.sh 的 entering scheduler 全链（x86 的 kernel LMA 恒等窗口覆盖 VM 用户段 VA）；变红改动=删除 load_elf_into 的 supervisor 页 eviction（split_huge/grant_user_walk/unmap）；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-005；后果=A；可达=host；现有测试=page_size_tests::default_split_huge_reports_not_supported 断言 err()==Some(NotSupported)；变红改动=默认 split_huge 的 Err(NotSupported) 改 Ok(false)；已执行=exit 101（audit/tmp/mut-R005.log）；verdict=OK
- 覆盖表: 条目=R-006；后果=A；可达=host；现有测试=page_size_tests::validate_rejects_impossible_static_configurations 的 wrong_base 断言 Err(InvalidBasePageSize)；变红改动=删去 base_page_size != base 分支；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-007；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 zero_limit 断言 Err(InvalidPhysAddrLimit)；变红改动=删去 phys_addr_limit==0 分支返回 Ok；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-008；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 tiny_fallback 断言 Err(InvalidFallback)；变红改动=删去 fallback != FALLBACK_HUGE_PAGE_SIZE 合取；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-009；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 swapped 断言 Err(InvalidPreferred)；变红改动=删去 preferred != HUGE_PAGE_SIZE 合取；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-010；后果=A；可达=host；现有测试=page_size_tests::named_sizes_have_their_byte_values 断言 KIB_4.bytes()==4096；变红改动=KIB_4 由 Self(4096) 改 Self(2048)；已执行=exit 101（audit/tmp/mut-R010.log）；verdict=OK
- 覆盖表: 条目=R-011；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 MIB_2.bytes()==1<<21；变红改动=MIB_2 常量改 1<<22；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-012；后果=A；可达=host；现有测试=named_sizes_have_their_byte_values 断言 GIB_1.bytes()==1<<30；变红改动=GIB_1 常量改 1<<29；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-013；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(0)==None；变红改动=try_from_bytes 对 0 特判返回 Some(Self(0))；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-014；后果=A；可达=host；现有测试=construction_rejects_non_powers_of_two_and_sub_page_sizes 断言 try_from_bytes(2048)==None；变红改动=下界 >=4096 改 >=2048；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-015；后果=A；可达=host；现有测试=construction 测试断言 try_from_bytes(3000)==None；变红改动=删去 is_power_of_two 判定；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-016；后果=A；可达=host；现有测试=construction 测试断言 try_from_bytes(4095)==None；变红改动=删去 is_power_of_two 判定；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-017；后果=A；可达=host；现有测试=construction 测试断言 try_from_bytes(6144)==None；变红改动=删去 is_power_of_two 判定；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-018；后果=A；可达=host；现有测试=construction 测试断言 try_from_bytes(4096)==Some(KIB_4)；变红改动=下界 bytes >= 4096 改 bytes > 4096；已执行=exit 101（audit/tmp/mut-R018.log）；verdict=OK
- 覆盖表: 条目=R-019；后果=A；可达=host；现有测试=construction 测试断言 try_from_bytes(8192)==Some(PageSize(8192))；变红改动=构造上界收紧为拒绝 >4096；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-020；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 的 detect_boot_page_support::<MockBootArch>().unwrap()；变红改动=detect 在合法常量下返回 Err(InvalidBasePageSize)；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-021；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 base_page_size()==KIB_4；变红改动=detect 填入 MIB_2 作为 base；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-022；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 phys_addr_limit()==1<<52；变红改动=MockPaging::phys_addr_limit 的 Ok(1<<52) 改 Ok(1<<48)；已执行=exit 101（audit/tmp/mut-R022.log）；verdict=OK
- 覆盖表: 条目=R-023；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 preferred().size()==GIB_1；变红改动=preferred 填 MIB_2；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-024；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 preferred().supported()；变红改动=supports_huge_page(GIB_1) 返回 false；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-025；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 fallback().size()==MIB_2；变红改动=fallback 填 GIB_1；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-026；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 fallback().supported()；变红改动=supports_huge_page(MIB_2) 返回 false；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-027；后果=A；可达=host；现有测试=detect_reports_the_mock_platform_facts 断言 validate()==Ok(()); 变红改动=validate 对 Mock 常量返回 Err；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-028；后果=A；可达=host；现有测试=detect_rejects_untrusted_phys_addr_limit 断言 err()==Some(InvalidPhysAddrLimit)；变红改动=map_err 改 InvalidBasePageSize；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-029；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 zero_limit assert_eq 起点；变红改动=zero_limit.validate() 返回 Ok(()); 已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-030；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 断言 zero_limit 为 Err(InvalidPhysAddrLimit)；变红改动=错误变体改 InvalidBasePageSize；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-031；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 wrong_base assert_eq 起点；变红改动=wrong_base 校验放行返回 Ok(()); 已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-032；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 断言 wrong_base 为 Err(InvalidBasePageSize)；变红改动=错误变体改 InvalidPhysAddrLimit；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-033；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 断言 swapped 为 Err(InvalidPreferred)；变红改动=swapped 校验放行返回 Ok(()); 已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-034；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 的 tiny_fallback assert_eq 起点；变红改动=tiny_fallback 校验放行返回 Ok(()); 已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-035；后果=A；可达=host；现有测试=validate_rejects_impossible_static_configurations 断言 tiny_fallback 为 Err(InvalidFallback)；变红改动=错误变体改 InvalidPreferred；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-036；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating 断言 try_from_usize(bytes)==Some(size)；变红改动=try_from_usize 返回 None；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-037；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating 断言 try_as_usize()==Some(bytes)；变红改动=try_as_usize 恒返回 None；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-038；后果=A；可达=host；现有测试=usize_round_trip_is_checked_not_truncating 断言 try_from_usize(0)==None；变红改动=try_from_usize(0) 返回 Some(Self(0))；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-039；后果=A；可达=host；现有测试=default_split_huge_reports_not_supported 断言 split_huge(.err())==Some(NotSupported)；变红改动=默认 split_huge 返回 Ok(false)（与 mut-R005.log 同一变异）；已执行=exit 101（audit/tmp/mut-R005.log）；verdict=OK
- 覆盖表: 条目=R-040；后果=B；可达=host；现有测试=signal_context::tests 断言 SC_MAGIC/MF_FPU_INITIALIZED/MF_CONTEXT_SET/X86_FLAGS_USER 字面量值；变红改动=任一常量值改错（如 SC_MAGIC 0xc0ffee1→0xc0ffee2）；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-041；后果=B；可达=qemu；现有测试=riscv64 编译期 assert PLIC_MAX_HARTS==MAX_CPUS(32) 且 PLIC_WINDOW_LEN==0x40_0000，由 test-kernel-image-riscv64.sh 的 riscv64 镜像构建求值；变红改动=PLIC_MAX_HARTS 32→16；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-042；后果=A；可达=qemu；现有测试=riscv64 编译期 assert PLIC_MAX_HARTS==minix_types::MAX_CPUS；变红改动=PLIC_MAX_HARTS 改 33 触发 const assert；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-043；后果=B；可达=qemu；现有测试=riscv64 编译期 assert PLIC_RESOURCE_LEN==0x24_0000，test-kernel-image-riscv64.sh 构建求值；变红改动=PLIC_MAX_HARTS 改 16 使资源长变 0x22_0000；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-044；后果=A；可达=qemu；现有测试=riscv64 const _: assert!(PLIC_RESOURCE_LEN==0x24_0000)；变红改动=公式常数 0x20_0000 改 0x1f_0000；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-045；后果=B；可达=qemu；现有测试=riscv64 编译期 assert PLIC_WINDOW_LEN==0x40_0000 与 2MiB 倍数，test-kernel-image-riscv64.sh 构建求值；变红改动=向上取整掩码去掉 0x1F_FFFF；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-046；后果=A；可达=qemu；现有测试=riscv64 const assert PLIC_WINDOW_LEN.is_multiple_of(0x20_0000)；变红改动=圆整表达式改 & !0x1F_0000 破坏 2MiB 倍数（或改断言）；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-047；后果=A；可达=qemu；现有测试=riscv64 const assert PLIC_WINDOW_LEN<=0x60_0000；变红改动=PLIC_MAX_HARTS 调大或上界改 0x20_0000 触发断言；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-048；后果=A；可达=qemu；现有测试=riscv64 const assert PLIC_WINDOW_LEN==0x40_0000；变红改动=PLIC_RESOURCE_LEN 常量改错触发断言；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-049；后果=A；可达=qemu；现有测试=riscv64 const assert 窗口覆盖最后一个 S-mode context 结尾；变红改动=PLIC_MAX_HARTS 或 context 公式改小触发断言；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-050；后果=A；可达=host；现有测试=trap_dispatch 宿主编译把 x86_trap_dispatch_body 传入 mock register_trap_dispatchers，签名不匹配即编译失败；变红改动=首参改 &mut TrapFrame→u64；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-051；后果=A；可达=host；现有测试=同上，x86_syscall_dispatch_body 匹配 mock dispatch 第二参；变红改动=次参改签名；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-052；后果=A；可达=qemu；现有测试=x86_64 生产构建（test-paging-faultloop/test-timer-irq/xtask 镜像）编译 trap_dispatch 的注册调用；变红改动=x86 trap 回调签名改错；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-053；后果=A；可达=qemu；现有测试=x86_64 生产构建编译 syscall 回调签名；变红改动=syscall 回调签名改错；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-054；后果=A；可达=qemu；现有测试=aarch64 生产构建（xtask 镜像 / test-timer-irq-aarch64）编译 kernel leg 回调签名；变红改动=回调签名改错；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-055；后果=A；可达=qemu；现有测试=aarch64 生产构建编译 user leg 回调签名；变红改动=回调签名改错；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-056；后果=A；可达=host；现有测试=trap_dispatch::register_current_arch 在 x86 host 上每次编译检查该无操作入口存在；变红改动=删除/改签名 register_resched_entry；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-057；后果=A；可达=qemu；现有测试=aarch64/riscv64 生产启动（test-timer-irq-*）经 init_protection→register_current_arch 调用注册；变红改动=删去 trap_stub 转发调用；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-058；后果=A；可达=qemu；现有测试=riscv64 生产构建（test-timer-irq-riscv64 / test-kernel-image-riscv64）编译 kernel leg 回调签名；变红改动=回调签名改错；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-059；后果=A；可达=qemu；现有测试=riscv64 生产构建编译 user leg 回调签名；变红改动=回调签名改错；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-060；后果=A；可达=qemu；现有测试=x86_64 生产构建编译 ap_enable_lapic 的 enable_current_cpu_lapic 调用，AP 路径由 test-smp-aps 覆盖；变红改动=删去 enable_current_cpu_lapic 调用；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-061；后果=A；可达=host；现有测试=riscv64 构建求值 bootface.rs const assert NR_BOOT_MODULES==12；宿主 kernel_info::tests::ALL_MODULES 固定 12 槽，改 12→11 即编译失败；变红改动=NR_BOOT_MODULES 12→11；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-062；后果=B；可达=host；现有测试=gates::tests::bootface_span_literals_are_pinned 断言 include_str!(bootface_a64.rs) 含 const BUMP_SIZE 0x0200_0000 字面量；变红改动=BUMP_SIZE 字面量 0x0200_0000→0x0100_0000；已执行=exit 101（audit/tmp/mut-R062.log）；verdict=OK
- 覆盖表: 条目=R-063；后果=A；可达=qemu；现有测试=aarch64 生产镜像构建（xtask image / test-shim-bootmarks-aarch64）求值 const assert BUMP_BASE % BUMP_PAGE_SIZE==0；变红改动=BUMP_BASE 加 1 字节破坏对齐；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-064；后果=A；可达=host；现有测试=gates bootface_span_literals_are_pinned 钉 BUMP_SIZE 为 0x0200_0000（4096 的倍数），aarch64 构建另求值 const assert；变红改动=BUMP_SIZE 改非页对齐值；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-065；后果=A；可达=qemu；现有测试=aarch64 构建求值 const assert KERN_PHYS_BASE+KERN_SIZE<=BUMP_BASE，宿主 gates::module_dest_gate_rejects_kernel_overlap_and_overflow 覆盖运行时镜像/模块不重叠谓词；变红改动=KERN_PHYS_BASE 抬高越过 BUMP_BASE；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-066；后果=A；可达=qemu；现有测试=aarch64/riscv64 自引导构建（test-kernel-image-riscv64.sh / xtask）求值 const assert size_of::<BootStorage>()<=16KiB；变红改动=扩容 BootStorage 超 16KiB；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-067；后果=A；可达=host；现有测试=minix-boot boot_storage::tests 以 WIRE_MODULE_CAP 填充 12 槽并通过，bootface_common 构建期 assert WIRE_MODULE_CAP>=NR_BOOT_MODULES；变红改动=WIRE_MODULE_CAP 12→11 触发构建断言；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-068；后果=B；可达=host；现有测试=gates::tests::bootface_span_literals_are_pinned 断言 include_str!(bootface_common.rs) 含 const KERN_SIZE 0x40_0000；变红改动=KERN_SIZE 字面量 0x40_0000→0x20_0000；已执行=exit 101（audit/tmp/mut-R068.log）；verdict=OK
- 覆盖表: 条目=R-069；后果=A；可达=qemu；现有测试=aarch64/riscv64 构建求值 NAME_POOL const 断言 want.len()<NAME_SLOT；变红改动=NAME_SLOT 16→5 使 memory 名超槽；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-070；后果=A；可达=qemu；现有测试=aarch64/riscv64 构建求值 NAME_POOL 逐字节对 MODULE_NAMES 的 const 断言，宿主 xtask/boot-shim 另外钉 MODULE_NAMES 顺序；变红改动=build_name_pool 反向填池；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-071；后果=A；可达=qemu；现有测试=aarch64/riscv64 构建求值 NAME_POOL 槽 NUL 终止 const 断言；变红改动=name_slot 不写 NUL 终止符；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-072；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B1 合法 magic 过闸与 B4 bad_sig 负例在解引用前 halt；变红改动=table_magic_ok 改恒真；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-073；后果=A；可达=qemu；现有测试=test-kernel-image-riscv64-bootface.sh B2 以 12 槽 module_table 进入 place_modules 并走 module_table_ok 失败路径；变红改动=assert 的 >= 改 > 使 12 槽 panic；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-074；后果=A；可达=host；现有测试=gates::tests::module_dest_gate_rejects_kernel_overlap_and_overflow 断言 module_dest_ok 的边界/溢出/重叠拒绝；变红改动=module_dest_ok 的 <= 改 < 或去掉 checked_add；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-075；后果=A；可达=qemu；现有测试=test-riscv64-boot-full.sh 全链 12 模块落地后达 rc marker（test-kernel-image-riscv64-bootface.sh B2 覆盖空表早停臂）；变红改动=模块拷贝长度改 0 或目标偏移错（跳过 place_modules 复制）；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-076；后果=A；可达=qemu；现有测试=test-riscv64-boot-full.sh 12 模块名字池落地；变红改动=NAME_POOL 槽拷贝长度改 0/错槽；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-077；后果=A；可达=qemu；现有测试=test-riscv64-boot-full.sh 模块名由落地的物理池切片构成并供严格名字闸校验；变红改动=landed 长度用错（如固定 NAME_SLOT）使名字闸失配；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-078；后果=A；可达=host；现有测试=gates::tests::dtb_bounded_* 与 dtb_magic_is_pinned 钉住 40 字节头界与 magic，qemu bootface B1 实际读取合法头；变红改动=dtb_bounded 去掉 end<=dram_end 或 magic 恒真；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-079；后果=A；可达=host；现有测试=gates::tests::dtb_bounded_* 与 dtb_len_ok 宿主测试钉 totalsize 界，qemu bootface 经 fdt_layout 合法 blob 读取整块；变红改动=跳过 dtb_len_ok 或第二个 dtb_bounded；已执行=未单跑（本轮复跑语料外）；verdict=OK
- 覆盖表: 条目=R-080；后果=A；可达=qemu；现有测试=minix-boot fdt_layout::validate 的宿主拒绝矩阵覆盖全部容器错误（TooSmall/BadMagic/版本/块范围等），前置校验后 fdt::Fdt::new 的失败条件已被穷尽覆盖；变红改动=无合法可触发输入（该 Err 臂为防御性不可达）；已执行=不适用（前置 fdt_layout 校验使该 halt 臂对已校验输入不可达）；verdict=不适用(前置 fdt_layout::validate 已覆盖 Fdt::new 全部拒绝条件，本臂为防御性不可达)

SUBAGENT WORK END
