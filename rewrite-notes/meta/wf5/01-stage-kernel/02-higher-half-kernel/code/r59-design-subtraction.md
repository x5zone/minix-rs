<!-- wf5 {"body_sha": "7dcef4c33d1f526f9fac5a3f7937de7914e501b378c03373d5a09476cdbe4e60", "commit": "a660a6708939c0a2254b0992b5359c7781cba8cd", "dispatch": "ses_wf502highecode59designd362577b67bb", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r59-1e5072e2/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r59-1e5072e2/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r59", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch2. 四条不变量 — os/kernel-image/src/gates.rs:module_dest_ok 用 4096 计算模块落点跨度，而模块页由 BumpRegion 按 minix_boot::BUMP_PAGE_SIZE 分配，设计也要求页大小文字量统一读该常量；常量变化时重叠检查会偏小。最小修法：把 4096 换成 minix_boot::BUMP_PAGE_SIZE（当前同为 0x1000，语义覆盖不减）。依据: §Ch2. 四条不变量, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- [P2] §Ch3. 决策清单 — BootAlloc::region 先用 end == 0 判「未初始化」再 assert is_consistent，合法 resume 后把 end 破坏成 0 会静默返回 None，读取侧守卫不执行。最小修法：只在 start/next/end 全为 0 时返回 None，否则一律走 is_consistent 断言（或改成显式 Option<BumpRegion>/enum 状态）。依据: §Ch3. 决策清单, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- [P3] §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） — os/arch/src/arch/paging_ext.rs 的 bad_base_arch 测试模块导入 BootPageSupport 但未使用，与头注「测试模块不保留未使用导入」不符。最小修法：删掉该导入。依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- [P3] §Ch4. 衔接声明 — os/kernel/src/boot/higher_half.rs 的模块文档说开分页后 CPU 仍在低地址执行，但 v1 resume 腿从高半 _start 进入并在高半调用 jump_to_kmain，该句只对 direct-core 腿成立。最小修法：改成「direct-core 腿开分页后仍在低地址；v1 resume 腿已在高半」。依据: §Ch4. 衔接声明, fact:fact#F3

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, body-ch12:§1.1
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, body-ch12:§2.2A

## Probes
CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件；failures: []
删法: os/kernel-image/src/gates.rs:module_dest_ok 的 4096 可换成 minix_boot::BUMP_PAGE_SIZE；os/kernel/src/boot_alloc.rs:BootAlloc::region 的零端哨兵应收成「全零才未初始化」或显式状态；其余 12 文件未发现可整块删除且语义覆盖不减的 trait/newtype。
减法表: 本轮输入未附 SUBTRACTION-TABLE；按 12 个 rs 代码集核对 trait/newtype/间接层，未发现占位行，可删项已列在 Findings。

SUBAGENT WORK END
