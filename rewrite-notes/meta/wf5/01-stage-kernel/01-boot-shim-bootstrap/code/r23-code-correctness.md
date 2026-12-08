<!-- wf5 {"body_sha": "82326a8aec23b7d265e03c02056d8bcf3ac45cfc7e2aa401fbc4e22e973204a2", "commit": "16aaa1bc8d08326bc661b4cb1c5de771ad8006ac", "dispatch": "ses_wf501bootcode23codeca6f31b0bf934", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r23-b5cd3700/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r23-b5cd3700/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r23", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch2. 四条不变量 — D-I2 的来源约束只审计“已经投影的字节”，而 `memmap_source.rs` 的 `/memory` 与 `/reserved-memory` 解析在 `reg` 属性出现“完整元组 + 截断尾元组”时只数到完整元组（fdt 0.1.5 的 `reg()` 在 `stream.u64()?` 失败处静默结束迭代），截断声明既没有 `SourceRecord` 也不会报 `UnsupportedReservedDeclaration`，`/reserved-memory` 的保留页因此可能进入 PMM — 最小修法：遍历 `reg` 前用属性字节长度对 `(#address-cells + #size-cells) * 4` 取模校验，余数非零即拒绝（`/memory` 报 `UnsupportedMemoryReg`，`/reserved-memory` 报 `UnsupportedReservedDeclaration`），并补一条 trailing-truncated 用例 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — 对照: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F5
- §Ch2. 四条不变量 OPEN — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — 对照: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — 对照: §Ch1. 核心抽象, §Ch3. 决策清单, fact:fact#F4

## Probes
- CE-01: PASS — evidence: 表：failures=[]（9 个 os/**/*.rs 文件，CE-01 未列入失败，warnings 为 CE-02/CE-05/CE-06/CE-08）
- 反例: os/libs/minix-boot/src/memmap_source.rs:collect_arrays — 构造 `/reserved-memory` 子节点 `reg` = 一个 2/2 完整元组 + 一个截断尾元组，fdt 的 `reg()` 只产出前者，`child_tuples == 0` 不触发，`collect_owned` 仍返回 Ok；见 Findings 的 [P2]
- 回读: D-I2 的取整规则逐条对照 `push_span`、`declared_page_range`、`records_cover_mixed`：声明保留向外、固件前缀保持原始范围、free 记录保持原始范围；审计与投影三类取整一致
- 结构判定: 五个位置的锚点均可解析；P-1..P-8 的落点文件与符号（`KernelInfo`、`BootHandoffV1`、`WIRE_MEMMAP_CAP`、`WIRE_RESERVED_CAP`、`RamAuthority`、`SourceRecord`、`BootStorage`、`FileLoader`、`run_self_boot`、`normalize_param_buf`、`KinfoStruct`）均存在；Ch4 的 `prepare_and_enter_kernel_image`、`pair_and_classify`、`build_memmaps`、`cross_validate_config_dtb`、`assert_bootstrap_outside_memmap`、`enter_kernel_image_v1`、`resume_boot_pt_alloc` 均可解析
- 回读: D-I4 的四处调用点逐一核对：`run_self_boot` 的 `validate_requiring_sources`、`arch_boot_finish` 的 `validate_before_tables` + `check_boot_postconditions`、v1 解码在 `resume_boot_pt_alloc` 前的严格校验、`kmain` 入口的严格校验 + 后置校验，顺序与设计一致
- 未读懂处: 无

SUBAGENT WORK END
