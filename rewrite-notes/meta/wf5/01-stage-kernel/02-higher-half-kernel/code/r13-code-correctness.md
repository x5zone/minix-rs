<!-- wf5 {"body_sha": "84be926a50fae5cc4058f3e9a789b925081e6d9f1528a0613c29335edd6df0f7", "commit": "0b15cc73223ca4f34cc0d45a120266ce5c7e190a", "dispatch": "ses_wf502highecode13codec827996d953d9", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r13-0aac93dc/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r13-0aac93dc/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r13", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — 代码集注释与 panic 文本仍含读者无法解析的台账/里程碑编号：os/kernel/src/lib.rs:2832/2892 的「E1 slice 5」、1884/2971/3042/3115 的「A2 deduction record」、3876 的「D6 (08 §3)」、5066 的「F2 minimal closure」、5794 的「M6 (host-side)」、5086 与 7346 的「S-8」、2974 的「gh53/58」；承接 F-411d49a0baff，其列举的五处已清，但同一类仍在，读者没有这些账本，编号是零信息。 — 最小修法：删除这些编号与阶段名，各改写为一句自解释的英文结论或 [symbol](path) 锚点。 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch4. 衔接声明
- [P2] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — os/kernel/src/lib.rs:2924 的 `#[cfg(feature = "mock")]` 分支位于 `#[cfg(not(feature = "mock"))] pub fn init_proc_and_boot`（:2784）内，任何构建都不参与编译；且它把 `KernelInfo` 当 `BootReport` 用（`kernel_info.kern_phys_base`/`.kern_size`/`.boot_modules`/`.memmap` 都不存在，KernelInfo 只有 report/authority 两字段、无 Deref），说明该分支早已腐坏，外层 cfg 一改就是编译错误，读者却会以为 mock 路径有独立实现。 — 最小修法：删除这个不可达分支，只留生产分支（若确需 mock 路径，把函数拆成两份并各自加 cfg）。 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch4. 衔接声明
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — os/kernel-image/src/gates.rs:144 的 module_dest_ok 在 checked_add 之前做未检查的 `pages * 4096`：debug 下大 pages 直接 panic，release 下乘积回绕成小值（如 pages=2^52+1 只剩 4096），本应覆盖内核镜像的区间会被判为不重叠。 — 最小修法：先 `let Some(len) = pages.checked_mul(4096) else { return false; };`，再 `dest.checked_add(len)`。 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — os/kernel-image/src/gates.rs:65 的 dtb_bounded 把恒等 VA 上界硬编码为 `0x1_0000_0000`，权威常量是 os/arch/src/lib.rs 的 `BOOT_IDENTITY_MAP_END`（当前同值）：两处各写一份，日后只改一处就漂移。 — 最小修法：改用 `minix_arch::BOOT_IDENTITY_MAP_END`。 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
反例: os/kernel-image/src/gates.rs:dtb_bounded — 试图构造「DTB 指针在实际 DRAM 之外却通过界检查」：dram_end 是各 face 的固定常量（riscv 256 MiB、aarch64 512 MiB）而非 DTB 的 /memory，但 DTB 指针来自固件、表地址又受 select_boot_table 的 memmap 约束，未能构成可达反例。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） RESOLVED — F-411d49a0baff — "代码注释为英文自解释结论"
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） RESOLVED — F-bd8404c798cc — "状态：DESIGN；轴：02 = 内核镜像；01 = 交接载荷；代码注释为英文自解释结论"
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OPEN — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OPEN — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- §Ch1. 核心抽象 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F3, body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§2.1, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.5, body-ch12:§2.8
- §Ch4. 衔接声明 RESOLVED — F-72026cefccdf — "L9 三架构同判（跨距须恰好等于 `KERN_SIZE`），`x86_64.ld` 的 ASSERT 只是链接期上界兜底"

## Probes
- CE-01: PASS — evidence: 表：failures 为空，warnings 不含 CE-01
- CE-03: PASS — evidence: 表：failures 为空，warnings 不含 CE-03
- CE-04: PASS — evidence: 表：failures 为空，warnings 不含 CE-04
- CE-02: report-level（表列 warning；errno 语义轴归 design-review）
- CE-05: report-level（表列 warning；设计决策可追溯轴归 design-review）
- CE-06: report-level（表列 warning；抽象必要性轴归 design-review）
- CE-08: report-level（表列 warning；测试真断言轴归 test-audit）
- 覆盖范围: 19 个必读文件全部读完（os/kernel/src/lib.rs 7502 行分七段读全，无跳行），fact 与 body-ch12 也全文读完。
- 复核: 代码集内 grep B-X/PD22S2H/C2D-A64SGI/FIXLOG/SD-42/D-61/NK4-B/D-107/F-R34-01/I-48/D-084 零命中，且无 CJK 字符。
- 回读: §Ch4 的 L9 句与 check-layout.sh:check_arch 的 L9 实现（span 须等于 KERN_SIZE）一致；kernel-layout-assertions 腿见 .github/workflows/kernel-tests.yml:107。
- 范围疑问: os/kernel/src/clock.rs:decrement_quantum_in_with_delta 以 bsp_cpu_id() 读 per-CPU TSC 基线（其文档自称 per-CPU），AP 上会按 BSP 基线算 delta；根因文件不在本次代码集。

SUBAGENT WORK END
