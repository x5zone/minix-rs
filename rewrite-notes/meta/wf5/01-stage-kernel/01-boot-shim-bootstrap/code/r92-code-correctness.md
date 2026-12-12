<!-- wf5 {"body_sha": "ef08ff6f494352ac4a16ca0b466bf053d48ebbc73206d110ad46b3f4bf22a1cc", "commit": "f17d0f5f012ce056b62cf3aee081f906eba1f93b", "dispatch": "ses_wf501bootcode92codeca83580ad3e11", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r92-7e06812e/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r92-7e06812e/inputs/body-ch12-ffb20015.md": 1.0}, "role": "code-correctness", "round": "r92", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch2. 四条不变量 — [WireSourceRecord](os/libs/minix-boot/src/handoff_v1.rs) 的 `decode` 只拒绝 `end_hi > 1`，却接受 `end_hi == 1 && end_lo != 0`（末端大于 2^64，任何物理投影都不可能表示），伪造或损坏的 wire 记录因此可以覆盖任意 memmap 跨度并通过 `audit_source_coverage`，违背 D-I2 的来源可追溯与 decode 的 fail-closed 承诺 — 在 `decode` 中拒绝 `end_hi == 1 && end_lo != 0`（即要求 `end_exclusive <= 2^64`），并补一条 noncanonical 镜像测试 — 依据: §Ch2. 四条不变量, §Ch1. 核心抽象
- [P2] §Ch3. 决策清单 — P-6/P-7/P-8 落点注释把审计与设计编号写进代码：[load_boot_modules_into](os/boot-shim/src/loader.rs) 的 `A check of 36 module ELFs (12 × 3 architectures)`、[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 的 `See §3.2.2`、[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 的 `doc 01 §3.2.2`；这些计数和指针违反本节末尾的注释纪律（不写调试计数/台账编号，注释自包含），读者无法解析 — 改为直接写不变量（如最后一个 PT_LOAD 文件末端之后只剩非装载节），删除 `36` 与 `§3.2.2` 指针，或给出可解析的 `[symbol](path)` 锚点 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明；三件载荷、单一校验体、权威分离与代码落点一致
- §Ch1. 核心抽象 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）、§Ch2. 四条不变量、§Ch3. 决策清单；三份数据与一条衔接的落点可逐项指认
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量, §Ch1. 核心抽象
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — 对照 §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）、§Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单；01/02 分界、UEFI EBS 与直核/ U-Boot 交接声明与代码一致

## Probes
- 反例: `WireSourceRecord::encode(&valid_record())` 后把 `end_hi` 置 1、`end_lo` 置 1，`decode()` 仍返回 `Some`，范围末端大于 2^64，该记录可覆盖任意 memmap 跨度。
- 未读懂处: 无；必读文件按段读完，`§3.2.2`/`check-layout L9` 指注释里的外部引用，不是本报告未读材料。
- 可删句: `loader.rs` 的 36 模块审计计数；`kinfo.rs`/`boot_params.rs` 的 `§3.2.2` 指针（已列 §Ch3 P2）。
- 回读: 重读 `KernelInfo::validate_view`、`BootStorage::report`、`run_self_boot` 的校验与提交顺序，未发现第二个 P0/P1。
- 结构判定: 五节设计与代码落点一一对应；仅 wire 解码边界与注释纪律需修。
- 范围疑问: `memmap_source.rs` 中 `PHYS_END` 的文档首句像误挂在常量上（描述的应是 `declared_page_range`），该符号不在本单元清单，未写成 finding；`bootface_common.rs` 的 `SelfBootParams.kern_size` 注释 `check-layout L9` 同样不在本单元清单，未写成 finding。

SUBAGENT WORK END
