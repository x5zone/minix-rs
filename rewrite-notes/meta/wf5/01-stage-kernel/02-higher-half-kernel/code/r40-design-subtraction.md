<!-- wf5 {"body_sha": "1fd5a36c1c0dd7c6b6acb86e9926b3a31265d7367c882a026069b85516ec8427", "commit": "93d56a44e5b55a152014f4107183e5a7c3feebfb", "dispatch": "ses_wf502highecode40designe738706eb0a3", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r40-6a7484d3/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r40-6a7484d3/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r40", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — `ImageBump::alloc` 对同一游标把 `image_bump_alloc` 算了两遍：`fetch_update` 闭包只留 `end`，成功后拿返回的旧游标再算一次 `aligned` 并 `expect`；改成一次算出的 CAS 循环后，成功条件仍是「存在对齐区间」，语义覆盖不减。 — 最小修法：`os/kernel-image/src/main.rs` 的 `ImageBump::alloc` 用 `compare_exchange_weak` 循环替换 `fetch_update` 加第二次调用；同族终态是保留 `ImageBump` 单字段、`IMAGE_HEAP` 与 `#[global_allocator] static`（GlobalAlloc 契约所需，不是冗余）。 — 依据: §Ch2. 四条不变量
- [P3] §Ch2. 四条不变量 — `SelfBootParams.kern_size` 是 `bootface_common::KERN_SIZE` 在同模块内的第二份来源：两个面都只传 `KERN_SIZE`，而 J2 已声明跨距以 `KERN_SIZE` 为准；删掉该字段并让 `run_self_boot` 直接用 `KERN_SIZE`，语义覆盖不变（当前没有面传别的值），还消掉「面传错值」这一类可命名错误。 — 最小修法：`os/kernel-image/src/bootface_common.rs` 的 `SelfBootParams` 去掉 `kern_size`，`run_self_boot` 内四处改用 `KERN_SIZE`；同族终态是保留 `KERN_SIZE`、`gates.rs` 的字面量钉扎与三份 `.ld` 的链接期上界 ASSERT（M-2 已否决 defsym 合并）。 — 依据: §Ch2. 四条不变量

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F3, body-ch12:§2.2A, body-ch12:§2.4
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, fact:fact#F1
- §Ch2. 四条不变量 OK — §02-design.v4, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.2A, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — §02-design.v4, §Ch2. 四条不变量, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — §Ch2. 四条不变量, body-ch12:§1.3, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs；failures 空、freeze_failures 空，warnings 仅 CE-02/CE-05/CE-06/CE-08（报告层判据），不含 CE-01。
- 删法: §Ch2 os/kernel-image/src/main.rs:ImageBump::alloc 的第二次 image_bump_alloc 可删（CAS 循环一次算出 aligned/end）；同族已核到终态：ImageBump 单字段、IMAGE_HEAP、#[global_allocator] static 必须保留。
- 减法判定: CE-06 轴独立复核：本单元代码集没有单实现加单导入者的 trait（HugePages 4 个实现、HigherHalf 3 个生产实现加 mock），未发现 P0 到 P2 级新增抽象。
- 减法棘轮: 本轮输入没有 SUBTRACTION-TABLE 表（它属 design-review 的报告，本角色不读），无法做行数对账；我核到 Ch3 决策表覆盖 HigherHalf(M-8)、HugePages(M-5)、BootAlloc(M-10)、KERN_SIZE(M-6)、Step 1 窗口(M-11) 五族。
- 回读: 正文 §3.5/§5.2 仍把 KERN_SIZE 锚在 bootface.rs/bootface_a64.rs，而代码与设计 J2 都在 bootface_common.rs；正文归文档审查，不在本单元位置表内。
- 范围疑问: bootface.rs/bootface_common.rs 的 [ARCH: FW_PAYLOAD ...] 只在代码里出现；若该偏离归 02，则设计/正文两处缺标记，若归 01，应在 01 的文档/设计核对。

SUBAGENT WORK END
