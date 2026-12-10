<!-- wf5 {"body_sha": "825c51ab4fff0fe8d83d50ec2c5c0303779059ed364459aee7793b074cc013eb", "commit": "710647e8f3ffb250ab46c5ea34449f0fc2e59126", "dispatch": "ses_wf501bootcode53design778ccc647a1b", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r53-2e75f76c/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r53-2e75f76c/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r53", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch3. 决策清单 — P-1 的跨镜像 `BootHandoffV1` 是对 C“直接传 `kinfo_t*` 与一组全局”的架构演进，但 `os/libs/minix-boot/src/handoff_v1.rs` 与 P-1 行都没有 `[ARCH: ...]` 标注；Ch1.3 的标注写在 `BootReport` 之后，`BootHandoffV1` 自身没有承接同一句，设计与代码两处口径不齐。 — 在 P-1 行与 `os/libs/minix-boot/src/handoff_v1.rs` 模块头补同口径 `[ARCH: C 无跨镜像 wire；接收侧在 .bss 重建]`，后续正文 Ch3/Ch4 引用同一句。 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- [P2] §Ch3. 决策清单 — P-7 的 48 B 载荷有 16 B 死重：`freepde_start` 无生产者也无 Rust 读者，`vir_kern_start` 只有生产者、Rust 侧无读者；`KinfoStruct` 本就不是 C ABI 的整结构镜像，保留它们换不到字段序兼容，只多出布局测试与 RS 的硬编码偏移。 — 删掉两字段，把 `KinfoStruct` 缩到 32 B（`user_sp`、`nr_procs`、`nr_tasks`、`release`、`version` + 对齐填充），同步把 RS 的 `buf[8..16]` 改为 `buf[0..8]`、删掉 `LAST_KINFO_PAYLOAD` 及其测试，并把 `kinfo_payload` 的 `Option` 分支与 `getinfo_kinfo` 对 `kernel_info()` 的读取一并去掉，最后更新 P-7 的 `[ARCH]` 载荷说明。 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- 删法: §Ch3. 决策清单 — 逐项试删后只有 P-7 的 `freepde_start`/`vir_kern_start` 两字段可整块删（16 B），其余决策项各有合同或真实消费者，未见可整块删除的抽象层。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — fact:fact#F5, body-ch12:§1.3
- §Ch1. 核心抽象 OK — fact:fact#F5, body-ch12:§1.3
- §Ch2. 四条不变量 OK — fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — fact:fact#F3, body-ch12:§1.3

## Probes
- 读取: `minix3/minix/kernel/main.c` 已覆盖 1–522 行（100%）；新增覆盖的 260–522 主要包括 `kmain` 尾段、`announce`/`shutdown`、`cstart`、`get_value`/`env_get` 与两个小函数，其 `cstart`/`BKL_LOCK`/`proc_init` 顺序只印证 §Ch2 的 I3 边界，不改本轮 verdict。
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件，failures=[]，freeze_failures=[]
- 删法: §Ch3. 决策清单 — P-7 的 `freepde_start`/`vir_kern_start` 两字段删掉后五个有读/产者的字段仍完整，载荷 48 B 降到 32 B；其余决策项逐项试删未见整块可删的层。
- 回读: Ch1.3 的九个 `BootReport` 字段在 `KernelInfo.report` 只存一份，D-I1–D-I4 的校验时序在 `arch_boot_finish`、`arch_boot_resume_v1`、`kmain` 三处与设计一致。
- 范围疑问: `01-code-scope.txt` 列出的 `ValidationLevel`、`as_report`、`getinfo_kinfo_payload`、`kernel_virt_base`、`kernel_virt_base_from` 在代码中已不存在；本轮按派发提示的全量审处理，未对这些符号单列 finding。

SUBAGENT WORK END
