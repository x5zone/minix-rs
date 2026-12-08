<!-- wf5 {"body_sha": "c48bd4c0d94d219bf30563fb6eb14ac3ee6d760ee3c57173132e2a4375d259f7", "commit": "5e2c602a1e2b56d17abdb842a064fc80ac387f55", "dispatch": "ses_wf501bootcode24design01e382cc69a5", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r24-919f34b0/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r24-919f34b0/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r24", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付"
- §Ch1. 核心抽象 RESOLVED — F-47bf102129cd — "C 的 add_memmap 把可用内存截在 4 GiB（pg_utils.c LIMIT 0xFFFFF000，i386 的地址空间限制），Rust 三架构保留 4 GiB 以上的 RAM"
- §Ch2. 四条不变量 RESOLVED — F-7f5a5e53964e — "`ValidationLevel::Standard`（`KernelInfo::validate`）没有生产消费者，只供宿主测试手工构造 `KernelInfo` 时使用"

## Probes
- CE-01: PASS — evidence: 表：failures=[]，CE-01 未在 warnings 中
- CE-02: PASS — evidence: 表：failures=[]，CE-02 为 warning（非 FAIL）
- CE-03: PASS — evidence: 表：failures=[]，CE-03 未在 warnings 中
- CE-04: PASS — evidence: 表：failures=[]，CE-04 未在 warnings 中
- CE-05: PASS — evidence: 表：failures=[]，CE-05 为 warning（非 FAIL）
- CE-06: PASS — evidence: 表：failures=[]，CE-06 为 warning（非 FAIL）
- CE-07: PASS — evidence: 表：failures=[]，CE-07 未在 warnings 中
- CE-08: PASS — evidence: 表：failures=[]，CE-08 状态 REPORT（非 FAIL）
- 删法: §Ch1–§Ch4（对照 os/libs/minix-boot/src/{boot_storage,kernel_info,memmap_source,handoff_v1,handoff_v1_write}.rs、os/kernel/src/{misc,lib}.rs、os/boot-shim/src/{loader,uboot_main,uefi_helpers}.rs）：无可整块删除项；`BootReport` 与 `KernelInfo` 的字段重合不构成合并理由，合并会让 `authority` 退回可空、D-I2 的权威域分离失效；`BootStorage` 的提交位与 `fill_*` 家族一一对应，删任一位都会让“已写槽位、未提交长度”的可表示状态回来。
- 未读懂处: 无；§Ch4 的 `fill_map_tables` 配对面与 `pair_and_classify`、`build_memmaps` 的“仅 QEMU 测试路径”约束均在 `uefi_helpers.rs` 逐行核对。
- 可删句: 无；§Ch3 的落点注释纪律段是 L1 规则的摘要，删掉会让设计对落点注释的约束消失，保留成本低于重建成本。
- 回读: §Ch2 D-I2 的取整差异句与 `memmap_source.rs` 的 `push_span`/`declared_page_range`、C `pg_utils.c` 的 `add_memmap` 逐行比对，差一页的口径准确。
- 结构判定: 五位置均可整读；Ch1 的“三份数据 + 一条衔接”与 `KernelInfo`/`BootReport`/`BootHandoffV1` 三层一致，Ch4 的 01/02 分界与 `pre_init`/`head.S` 锚点一致。
- 减法棘轮: 本轮派发未附 `## SUBTRACTION-TABLE`；按 brief 逐项核对了新增 trait/newtype/间接层（`FileLoader`、`BootStorage`、`BootReport`、`ValidatedKernelImage`、`RamAuthority`、`ValidationLevel`、`MapCounts`），无占位行或漏记项。

SUBAGENT WORK END
