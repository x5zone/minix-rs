<!-- wf5 {"body_sha": "12962fb6b895fcef49e7f55f67cddce8626650f0fd5fb7b715594a2047aef4c0", "commit": "594ef1813f35317a2f69044ad1946a679b820c91", "dispatch": "ses_wf502highecode36codec1d51d7aa6d98", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r36-bba43b66/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r36-bba43b66/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r36", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: §Ch2. 四条不变量, §Ch3. 决策清单, fact:fact#F1, body-ch12:§2.2A
- §Ch1. 核心抽象 OK — 依据: §02-design.v4, §Ch2. 四条不变量, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, body-ch12:§2.4
- §Ch3. 决策清单 OK — 依据: fact:fact#F4, body-ch12:§2.2, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.5, body-ch12:§2.7

## Probes
- CE-01: PASS — evidence: 表：failures=[]，warnings 只有 CE-02/CE-05/CE-06/CE-08（CE-01 未报）；代码集 crate 根均带 `#![no_std]`，`build.rs` 属宿主脚本例外
- CE-03: PASS — evidence: 表：failures=[]，warnings 不含 CE-03；通用层无 CR3/PTE/MSR 等硬件名（`paging_ext.rs` 在 os/arch 属豁免目录）
- CE-04: PASS — evidence: 表：failures=[]，warnings 不含 CE-04；代码集无 `Rc`/`RefCell` 跨 CPU，BKL 临界区无 sleep/schedule/IPC
- 反例: os/kernel-image/src/gates.rs:module_gate — 试构造「模块源区间与 bump 池相交却绕过判据」：src 起点在池内被 `SourceOverlapsBump` 拒；src 端点溢出（phys 近 u64::MAX、len 巨大）先被 `in_memmap_range` 的 `checked_add` 拒；src 恰从 `bump_end` 起始被放行（半开区间语义正确）。三种输入均无绕过，未判 finding
- 范围疑问: os/kernel-image/src/main.rs:_start（aarch64）在 MMU 关闭时用 `ldaxr/stlxr` 做 hart 选举；ARM 对非 Normal 内存的独占访问是 CONSTRAINED UNPREDICTABLE，真实硬件上 `stlxr` 可能永败而在此循环挂起。该序列不在 02 设计认领的符号内，按范围疑问记录，不判 finding
- 回读: SKIP_BUILD=1 实跑 os/kernel-image/check-layout.sh all：三架构 L0–L10 全 PASS（含 L9 实测跨度 0x400000 = KERN_SIZE、L7 栈在 .bss 尾且 top == __bss_end、L4 每组平移一致、L10 C 段归属）；readelf 另确认 .rodata 为独立 PF_R-only PT_LOAD
- 未读懂处: 无（27 个必读文件全部读完）

SUBAGENT WORK END
