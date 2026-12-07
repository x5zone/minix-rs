<!-- wf5 {"body_sha": "145beca3ab4baf63990c43f26e12b499fbafca6b65a1e6af7843f94ba27d0771", "commit": "2a26e4bcb8d4701a6c3782be75a8b84dd2ac3c8c", "dispatch": "ses_wf501bootcode09codec3ce1a902fb85", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kerninfo.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r09-48a96a5c/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r09-48a96a5c/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r09", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-7 把 `vir_kern_start` 列为“六个有读者字段”之一，但该字段在 `os/libs/minix-types/src/types/kinfo.rs` 与 `os/kernel/src/misc.rs` 的 `getinfo_kinfo` 里只有构造和布局测试，仓内没有读者，正文 §3.2.2 也自认“仓内零读者”。 — 把 P-7 的表述改成“五个有读者字段 + `vir_kern_start`（C 语义位，仓内暂零读者）”，并同步 `kinfo.rs` 的文档注释。 — 依据: §Ch3. 决策清单, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）
- [P3] §Ch3. 决策清单 — `os/libs/minix-boot/src/boot_params.rs` 的模块注释把参数表标签指向正文 §3.4，`os/libs/minix-types/src/types/kinfo.rs` 的 affected-field 注释也写 §3.4，但正文对应标签与字段表实际在 §3.2.2。 — 把两处注释的章节号改为 §3.2.2（`freepde_start` 的 §3.4.3 指路保留）。 — 依据: §Ch3. 决策清单, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）
- [P3] §Ch1. 核心抽象 — 第 4 条写“01/02 分界与校验时序见 Ch4”，但 Ch4 的校验时序只回指 D-I4，实际时序在 Ch2。 — 改成“01/02 分界见 Ch4，校验时序见 D-I4（Ch2）”。 — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- [P3] §Ch1. 核心抽象 — “镜像如何摆放归 02”以及 Ch4 的“02 管……摆放”没有区分 LMA 段拷贝与虚拟地址布置，而 `os/boot-shim/src/loader.rs`（01）已经计算 ELF 布局并把段拷到 `p_paddr`，正文 §4.9 也把 LMA 段拷贝归 01。 — 明确写成“LMA 段拷贝/ELF 取件归 01，链接布局契约与虚拟地址布置、映射、进入归 02”，并同步 Ch4 的 02 职责表述。 — 依据: §Ch1. 核心抽象, §Ch4. 衔接声明

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, body-ch12:§1.3
- §Ch2. 四条不变量 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, body-ch12:§1.2, body-ch12:§2.1, fact:fact#F5
- §Ch3. 决策清单 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch3. 决策清单, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：代码集 10 个 os/**/*.rs 文件；failures 为空，CE-01 不在 warnings（CE-02/05/06/08 为报告项）。
- 反例: §Ch3 P-7 的“六个有读者字段”在 os/libs/minix-types/src/types/kinfo.rs 与 os/kernel/src/misc.rs 中只能找到生产者、布局测试和 `getinfo_kinfo` 的填充，`vir_kern_start` 没有仓内读者；body §3.2.2 也写“仓内零读者”。
- 回读: §Ch2 D-I4 的直核发送/接收、跨镜像 decode/store、kmain 四道门与 os/kernel/src/lib.rs 的 `arch_boot_finish`/`kmain` 顺序一致；§Ch4 的 EBS 后 `cross_validate_config_dtb`/`assert_bootstrap_outside_memmap`/`enter_kernel_image_v1` 与 os/boot-shim/src/uefi_helpers.rs 一致。
- 结构判定: 设计—代码对位整体成立；未发现 wire 指针、BKL 内 sleep/schedule/IPC、或 errno 偏离 C 的证据。
- 未读懂处: §Ch4 的“02 管……摆放”与 body §4.9 的 LMA 段拷贝归属需要读者自行合并，已另记 [P3]。

SUBAGENT WORK END
