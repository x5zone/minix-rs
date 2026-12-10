<!-- wf5 {"body_sha": "9eedf8424f60ca1cc3495ee921ba9f07039f17f67702c1595c017dbb4f95c4c2", "commit": "a3099697d7a37fa4d4e346cc7618172d137a29b1", "dispatch": "ses_wf501bootcode50design3203196e0c13", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r50-77b34e71/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r50-77b34e71/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r50", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F1, body-ch12:§1
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §Ch2. 四条不变量, body-ch12:§1.2, body-ch12:§2
- §Ch3. 决策清单 OK — 依据: §Ch3. 决策清单, fact:fact#F3, body-ch12:§1.3
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明, fact:fact#非主线, body-ch12:§1.0

## Probes
- 删法: §Ch3.P-7 — 已把 kern_stack_top / user_sp / syscall_entry 从 wire 拿掉，改由 kern_virt_base+kern_size 与编译期常量在两端各自推导，语义覆盖不减（misc.rs::kinfo_payload 与 KernelInfo::kern_stack_top 即两端推导）；余下 vir_kern_start 有生产者、Rust 侧无读者但承载 C kinfo 字段序对位，删它会让 GET_KINFO 用户态读者按偏移读错字段，故不可再删 —— 可删空间在此已收敛
- CE-01: PASS — evidence: 表：failures=[] / freeze_failures=[]，warnings=[CE-02, CE-05, CE-06, CE-08] 非阻断；无 FAIL 行
- 核对范围: 被审对象 §Ch1–Ch4 全部位置，逐条对照 bootface_common.rs::run_self_boot/place_modules、boot_storage.rs::BootStorage/BootReport、kernel_info.rs::validate_view/kern_stack_top、handoff_v1.rs 的 cap 与 plain round-trip 守卫、memmap_source.rs 的 RamAuthority/AddressDomain 与 push_span/audit_source_coverage_for、loader.rs 的 FileBytes/FileLoader/entry==VMA 断言、misc.rs::getinfo_kinfo/kinfo_payload、kinfo.rs::KinfoStruct、boot_params.rs::normalize_param_buf，以及 C 基线 main.c::kmain 与 pre_init.c::get_parameters；三个作者豁免项（RamAuthority、FileBytes vs Cow、AddressDomain::Virtual）按豁免不重报

SUBAGENT WORK END
