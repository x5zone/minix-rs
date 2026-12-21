<!-- wf5 {"body_sha": "d211198611b3b58130b9a450c2b4d850c6877dc579e02213a6a2499f0cb7a00d", "commit": "044049739dbd6d0587b084990b29585e5ac42244", "dispatch": "ses_wf502highecode62codecdc53010d066f", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r62-e529bf38/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r62-e529bf38/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r62", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch4. 衔接声明 — `span_overlaps` 对空窗口并不返回假：`span_overlaps(0x1000, 0x2000, 0x2000, 0x2000)` 的窗口 `[0x2000, 0x2000)` 为空，函数却因 `len > 0 && pa < hi && pa + len > lo` 三条同时成立而返回真，与「span_overlaps 对空区间返回假」的字面表述不符；现有调用点的窗口都由 `PhysRange::new`/`BootWindows::push` 保证非空，故只是记录级。最小修法：谓词加 `lo < hi`，或把该句改成「零长 span 返回假」。依据: §Ch4. 衔接声明

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F3, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 RESOLVED — F-c23be027cc3b — "16 字节对齐只在 `boot_validate_and_prepare` 预检，入口 SP 由 QEMU `kmain_verify` 检查"
- §Ch4. 衔接声明 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F4, body-ch12:§1.3, body-ch12:§2.5

## Probes
- 反例: os/kernel-image/src/gates.rs:span_overlaps(0x1000, 0x2000, 0x2000, 0x2000) 返回 true，空窗口 [0x2000,0x2000) 不含任何地址却判相交；最小修法 lo < hi。
- CE-01: PASS — evidence: 表：failures=[], freeze_failures=[]（代码集 12 个 os/**/*.rs；crate 根 no_std 见 os/libs/minix-elf/src/lib.rs、os/kernel-image/src/gates.rs、os/kernel-image/src/main.rs）
- CE-03: PASS — evidence: 表：failures=[], freeze_failures=[]（本篇通用接口只出现 PageSize/HugePages 等能力语义，硬件名留在 arch 实现）
- CE-04: PASS — evidence: 表：failures=[], freeze_failures=[]（内核代码无 Rc/RefCell 跨 CPU；BKL 见证面的范围外疑问见下）
- CE-08: REPORT（warning）— evidence: 表："CE-08": "REPORT"；CE-02/CE-05/CE-06 亦在 warnings 列表，语义判定归 design-review/test-audit
- 范围疑问: os/kernel/src/lib.rs:finish_and_restore 在 `bkl_unlock()` 之后调 `restart_local_timer()`，后者在非 test 构建用 `BklSection::assume_held()`（debug 构建断言 BKL 已持，会直接 panic；release 单核只是见证违约，SMP 下对 SMP_STATE 的 &mut 读取与持锁方并发）。该符号属调度尾部（10-switch-to-user），不在 02 认领范围，留给后续篇目。
- 可删句: os/libs/minix-elf/src/lib.rs 的 “previously only the boot path checked this”/“the old `continue` behavior” 与 os/kernel/src/lib.rs 的 “the old bug cannot recur”/“used to rely on an earlier test” 带修复史口吻；非阻断，建议改成陈述当前不变量。

SUBAGENT WORK END
