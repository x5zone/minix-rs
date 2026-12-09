<!-- wf5 {"body_sha": "34c3211e7ad94c4c4754ef36ab7883c39b7ea62cf0df425a11e8c022553341dc", "commit": "6ce4e7a5cccb5d45b4fc301204a00b2449cf6bbd", "dispatch": "ses_wf501bootcode40codec6bd831c644d1", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r40-d297d333/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r40-d297d333/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r40", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-8 的落点 `os/libs/minix-boot/src/boot_params.rs` 里 `ParamStats::dropped` 的字段文档承诺「the untouched input tail is dropped uncounted」，实现却对容量门关闭后的每条合法记录都累加 dropped（24 B 输出缓冲、输入 `A=1 BBBBBBBBBBBBBBBBBBBB=2 C=1` 时 dropped 为 2），读者会误以为该计数至多 1 — 最小修法：把该字段文档改为「容量门关闭后，后续每条合法记录都计入 dropped 且不再写入」，或按文档改为只计第一次失败 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, fact:fact#F1
- §Ch1. 核心抽象 OK — fact:fact#F1, body-ch12:§1.1, body-ch12:§2.2
- §Ch2. 四条不变量 OK — fact:fact#F2, fact:fact#F5, body-ch12:§2.1
- §Ch3. 决策清单 OK — fact:fact#F3, body-ch12:§1.3, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — §Ch3. 决策清单, body-ch12:§2.2

## Probes
- 反例: 针对 §Ch2 D-I2/D-I4，逐条核对 os/libs/minix-boot/src/kernel_info.rs 的 validate_view、memmap_source.rs 的 audit_source_coverage_for 与 records_cover_mixed、bootface_common.rs 的 run_self_boot，未找到能破坏不变量又逃过校验的具体输入。
- CE-01: PASS — evidence: 表：failures 为空，warnings 为 CE-02/CE-05/CE-06/CE-08（CE-08 状态 REPORT），代码集 9 个 os 下的 Rust 文件。
- 范围疑问: 01-code-scope.txt 仍引用 ValidationLevel 与 getinfo_kinfo_payload，当前代码里对应 validate_view 的两级 Option 与 kinfo_payload；kernel_info.rs 与 misc.rs 已按全量审。

SUBAGENT WORK END
