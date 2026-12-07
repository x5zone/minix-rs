<!-- wf5 {"body_sha": "0a1e0b98cd242fe251fd888d55f71bd575f9a532e6769d666c81d5e7cf0dbd1b", "commit": "1f8ff3c3586615f0ed9b25ba36366cd9d54b6c85", "dispatch": "ses_wf501bootcode10designd6f8a796b8cd", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kerninfo.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r10-f4ed39e0/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r10-f4ed39e0/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r10", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch3. 决策清单 — 落点代码仍留中文注释（os/boot-shim/src/loader.rs 的测试注释、os/kernel-image/src/bootface_common.rs 的 place_modules 注释、os/libs/minix-boot/src/boot_storage.rs 的测试文档注释），直接违反本章末「注释一律英文」的落点纪律，也命中 code-review.md 明写的 P1-code-style。 — 将这三处中文注释改写为英文或删除中文复述，保留解释「为什么」的内容，不加台账编号。 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- [P2] §Ch3. 决策清单 — os/kernel/src/misc.rs 五处 SAFETY 注释写死「syscall.rs:245」作为 BKL 的 kernel_call_dispatch 出处，该行现为 reply_wire 的文档段，引用已失效。 — 改为符号引用「kernel_call_dispatch」或删去行号，不手写行号。 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, fact:fact#F1
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, fact:fact#F1
- §Ch2. 四条不变量 OK — §Ch1. 核心抽象, fact:fact#F2
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §Ch2. 四条不变量, fact:fact#F5

## Probes
- CE-01: PASS — evidence: 表：crate 根 no_std（kernel/boot-shim/minix-boot/minix-types/kernel-image 均声明）；非 test 代码无 std::/println!；4 处 std:: 全在 #[cfg(test)]（[std::panic](os/boot-shim/src/loader.rs) 等）。
- CE-02: PASS — evidence: 表：启动期错误 ElfError/DtbMemMapError/PairError 一律 fail-closed（panic/halt），不进入 syscall 面；GETINFO 面只用 errno.h 的 E2BIG/EFAULT/EINVAL/ENOSYS/EBUSY/EPERM/ENOMEM（C anchor: do_getinfo.c），无自造错误码。
- CE-03: PASS — evidence: 表：机械层 CE-03 无 failure；handoff_v1.rs/kernel_info.rs 只承载标量与字节分区，硬件名限于启动契约（bootface_common.rs 的 DTB/OpenSBI）与 arch 层。
- CE-04: PASS — evidence: 表：机械层 CE-04 无 failure，Rc/RefCell 命中仅限 test/mock 代码；[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 单所有者、启动期单 hart；内核共享态用 Atomic（misc.rs SPROFILING）；BKL 区间无 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：P-1..P-5 为 Rewrite（理由即否决跨镜像 ABI、合并表、裸来源、多所有者），P-6/P-7/P-8 标 [ARCH] 并有 C anchor（pre_init.c get_parameters、main.c kmain、param.h）；delta：本轮核对未发现需要新增或修改的设计决策，代码落点与 §Ch3 一致。
- CE-06: PASS — evidence: 表：新增抽象/实现与调用点/封住非法态 —— FileLoader（UefiFileLoader + UbootFileLoader + Mock，两通路真实调用）、ValidatedKernelImage（未 validate 不能加载）、RamAuthority（任意 InputObjectId 不能冒充 RAM 权威）、BootStorage（二次提交/未提交前缀不可表示）、KernelInfoView（KernelInfo/BootReport 两实现共用校验）；无 TODO/注释代码/过渡实现。
- CE-07: PASS — evidence: 表：五标签覆盖 [FileLoader](os/boot-shim/src/loader.rs)、[BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)；SAFETY 段写明不变量由固件恒等映射/链接脚本 LMA 不重叠/单 hart 建立；注释解释为什么。
- CE-08: PASS — evidence: 表：test | mechanism | assertion | mutation —— fill_modules_twice_is_refused（二次提交→panic）、test_load_boot_modules_panics_on_missing（缺模块→panic）、test_validate_requiring_sources_rejects_an_empty_partition（空来源→拒）、first_duplicate_key_wins（重复键→首个胜）、di1_wire_plain_fixed_width_round_trip_guard（wire 往返）、store_before_alloc_pin（validate 先于 store/resume）。
- 回读: 设计全文与代码集十个文件已通读，Ch4 的生产落点逐项 grep 复核。
- 结构判定: Ch1/Ch2/Ch3/Ch4 四段闭合，无缺节，三架构语义同一已在 Ch1 载荷抽象中体现。
- 未读懂处: 无。
- 可删句: 未发现必须删除的句子；Ch1 末句可并入 Ch3，但不影响判据。

SUBAGENT WORK END
