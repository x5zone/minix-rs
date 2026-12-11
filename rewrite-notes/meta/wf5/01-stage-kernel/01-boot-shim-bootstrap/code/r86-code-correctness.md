<!-- wf5 {"body_sha": "d56e593dc6849ba0fe61b75174ea42d86a909182fba72cf6d334f5a71d500756", "commit": "611037f88a40bd8e8dcfa65e0b124cc67154dac6", "dispatch": "ses_wf501bootcode86codec77ecc585c858", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r86-1656fb13/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r86-1656fb13/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r86", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch4. 衔接声明 — run_self_boot 只经 dtb_bounded 把 DTB 限制在 DRAM 与内核镜像跨度之外，没有把 DTB 和 /chosen 指向的 BootFileTable 与 bump 池 [bump_start, bump_end) 分开；若固件把其中之一放在 bump 池内（RAM 较小的机器上 DTB 常驻 RAM 顶端，可能落进该区间），place_modules 写入模块页后会覆盖仍被 fdt 引用的数据，后续 fdt_bootargs/平台源读到垃圾。 — 最小修法：在取模块页之前，对 dtb_pa..dtb_pa+fdt_total 与 table_pa..table_pa+size_of::<BootFileTable>() 各加一条与 bump 区间不相交的断言（或把 bump 区间并入 dtb_bounded/select_boot_table 的界）。 — 依据: §Ch4. 衔接声明, §Ch1. 核心抽象
反例: §Ch4 run_self_boot — 反例尝试：dtb_pa=0x83f0_0000（在 64 MiB DRAM 内、避开内核 [0x8020_0000,0x8060_0000)）时 dtb_bounded 放行，而 bump 池 [0x8200_0000,0x8400_0000) 含该地址；模块落位后 fdt 读到被覆盖的 DTB。该反例依赖固件 DTB 落点，未在支持配置上复现，故只记 [P3]。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明：三份数据与一条衔接、九个字段单份存储、D-I1–D-I4 与 os/ 代码逐条对应。
- §Ch1. 核心抽象 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F1, body-ch12:§1.1：三份接收对象、entry_point 只用于 ELF 校验、report() 只收三个标量均在 loader/boot_storage/kernel_info 中成立。
- §Ch2. 四条不变量 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F5, body-ch12:§1.2：D-I1 的布局守卫与固定宽度 round-trip、D-I2 的审计与按类取整、D-I3 的单所有者与一次性 fill、D-I4 的宽松/严格两级都可指认。
- §Ch3. 决策清单 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F5, body-ch12:§2.2：P-1/P-3/P-5/P-6/P-7/P-8 的落点符号存在且语义一致；P-2/P-6-A/P-6-B 是已裁决保留项，不再重报。
- §Ch4. 衔接声明 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, body-ch12:§1.0, fact:fact#F3：01/02 分工与 run_self_boot 的七个 halt 臂逐一对应；唯一 [P3] 是 bump 池边界加固，不阻断。

## Probes
- CE-01: PASS — evidence: 表：failures 为空（代码集 9 个 os/**/*.rs 文件）
- CE-08: REPORT — evidence: 表：`"CE-08": "REPORT"`
- CE 表其余: warnings 含 CE-02、CE-05、CE-06；failures 与 freeze_failures 为空，没有 FAIL 行可按 FATAL 报 finding。
- 覆盖: 必读清单 20 项（去重 19 份文件）全部读全：C 源 main.c/pre_init.c、代码集 9 个 .rs、上游 3 份、规则 5 份。
- 未读懂处: 无；五个被审位置都有第一手材料可核对。
- 边界存疑: run_self_boot 的 DTB/表地址界不含 bump 池（即 Findings 的 [P3]）。
- 范围疑问: memmap_source.rs 的 collect_arrays 对未对齐的完全相同 /memory 声明按 OverlappingMemoryRanges 拒绝而不是去重（它比较的是向内取整后的 panorama），与该文件「exact duplicate 只投影一次」的注释不完全一致；DtbMemoryMap 不在本篇判定范围。
- 执行模型: 本篇代码集无 Rc/RefCell 跨 CPU、无 BKL 临界区内的 sleep/schedule/IPC；BootStorage 是栈上单所有者，unsafe 块的 SAFETY 都写了前提来源（分配器合同或调用方保证）。

SUBAGENT WORK END
