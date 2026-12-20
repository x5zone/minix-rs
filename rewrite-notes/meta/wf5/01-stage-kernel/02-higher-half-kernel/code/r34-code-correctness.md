<!-- wf5 {"body_sha": "d94dae5fee5344ce9ff06db8078b924c36449eacd3597223f3494d63605631ba", "commit": "a988828df1a3797c9355f2b2ab93fedfc978347d", "dispatch": "ses_wf502highecode34codec5af5fbc2160d", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r34-f5a6ab4f/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r34-f5a6ab4f/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r34", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — `IMAGE_HEAP` 的类型对齐只有 1（`[u8; N]`），`ImageBump::alloc` 只把堆内偏移对齐到 `layout.align()`、不对齐地址，任何 `align` 大于链接器实际放置的合法 `Layout`（如 `Layout::from_size_align(8, 1<<21)`）都会拿到未对齐指针（UB）。最小修法：按基址算 skew 并在容量里扣除（`let base = (&raw mut IMAGE_HEAP).cast::<u8>() as usize; let skew = base & (layout.align() - 1);`），或给 `IMAGE_HEAP` 声明对齐包装并复核 L9 跨度仍在 `KERN_SIZE` 内。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） RESOLVED — F-42cfab5be3a8 — "代码注释为英文自解释结论且不含台账编号（与各 `.ld` 头注一致）"
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch2. 四条不变量 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量
- §Ch3. 决策清单 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch3. 决策清单
- §Ch4. 衔接声明 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch4. 衔接声明

## Probes
- CE-01: PASS — evidence: 表：failures 为空，warnings 只有 CE-02/CE-05/CE-06/CE-08，CE-01 未被判失败；bin main.rs 与 lib gates.rs 均为 `#![no_std]`，build.rs 是宿主构建脚本不在范围
- 反例: os/kernel-image/src/main.rs:ImageBump::alloc + os/kernel-image/src/bootface_common.rs:place_modules — 逐条核对两条 unsafe 前提：堆指针的写权限来源已改为 `(&raw mut IMAGE_HEAP)`（F-42cfab5be3a8 的修法在 566 行确认），模块名池的 `&'static str` 伪造只在分页开启前被读（`store_kernel_info` 先于 `arch_boot_impl`），未找到可构造的越界/别名反例；唯一留下的对齐前提见 Findings 的 P3

SUBAGENT WORK END
