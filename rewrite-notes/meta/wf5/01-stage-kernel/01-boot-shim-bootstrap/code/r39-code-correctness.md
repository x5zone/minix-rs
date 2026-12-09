<!-- wf5 {"body_sha": "313bdb4a055fab754f4687bc3d5a0543531f3657f0284cdd4f4633a8165604b5", "commit": "7983aa0c94971fcb37e2ea40d80f9c6f8744c1c9", "dispatch": "ses_wf501bootcode39codec996ec761e5c0", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r39-fd72351b/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r39-fd72351b/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r39", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

（无）

## Verdicts

- §01-design.v4 OK — §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F1, body-ch12:§1.0
- §Ch1. 核心抽象 OK — fact:fact#F1, fact:fact#F5, body-ch12:§1.1, body-ch12:§1.3
- §Ch2. 四条不变量 OK — fact:fact#F2, fact:fact#F5, body-ch12:§1.2, body-ch12:§2.1
- §Ch3. 决策清单 OK — fact:fact#F4, fact:fact#非主线, body-ch12:§1.3, body-ch12:§2.2
- §Ch4. 衔接声明 OK — fact:pre, fact:fact#F3, body-ch12:§2.3

## Probes

- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件；failures=[]、freeze_failures=[]；warnings=CE-02/CE-05/CE-06/CE-08（不含 CE-01）
- 反例: §Ch2 D-I4（校验先于消费）— 若任一入口先消费后校验即可判 P0；逐入口反证均不成立：os/kernel/src/lib.rs 的 arch_boot_finish 先 validate_before_tables + check_boot_postconditions 再 store/建表，v1 接收路径先 validate_requiring_sources + check_boot_postconditions 再 resume_boot_pt_alloc，kmain 入口亦先校验再消费。
- 反例: §Ch2 D-I2（来源可追溯）— 若任一 reserved 段无来源记录即可判 P0；核对 memmap_source.rs：固件前缀记录保持原始范围（审计不放大）、声明保留记录在审计侧按页向外放大，与 push_span 内向取整 / declared_page_range 向外取整一致，反例不成立。
- 范围疑问: 01-code-scope.txt 列出的 ValidationLevel / getinfo_kinfo_payload / kernel_virt_base 在代码中不存在（实为 validate_view / kinfo_payload / kernel_virt_base_from）；本轮对 kernel_info.rs 与 misc.rs 已按全量审。
- 回读: 设计 Ch1–Ch4 的符号落点（KernelInfo/BootReport/BootHandoffV1、WIRE_MEMMAP_CAP/WIRE_RESERVED_CAP、RamAuthority、fill_*、FileLoader/FileBytes、KinfoStruct 48 B、normalize_param_buf）均在本篇代码集中可解析，无失效引用。

SUBAGENT WORK END
