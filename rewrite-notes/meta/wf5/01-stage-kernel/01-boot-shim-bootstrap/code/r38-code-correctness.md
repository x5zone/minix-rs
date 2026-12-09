<!-- wf5 {"body_sha": "973a0faaae11e108ef6278aa0c3439e75e10594d06f17851ac14276ee53fa46d", "commit": "d49ea452f8d2d0c3291f6c00fd8eae48ae8196fd", "dispatch": "ses_wf501bootcode38codecbaeaedbed5f5", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r38-dd44555b/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r38-dd44555b/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r38", "rules": "b384e408983c9ffe", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-3 的落点括注把 `kinfo_payload` 的清零条件写成「无信封」，但直核生产面没有 wire 信封且 `KernelInfo` 已存储、GET_KINFO 的 `vir_kern_start` 非零，读者会误以为直核面返回 0；P-7 又把「48 B 布局」挂在 C 的 `kinfo_t` 下，而 C 的 `kinfo_t` 远大于 48 B — 最小修法：把 P-3 括注移到 P-7 并改写为「未存储 KernelInfo（宿主测试）时清零」，P-7 改写为「与 C 的 kinfo_t 字段序对位、载荷 48 B」 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, §Ch1. 核心抽象, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — §Ch3. 决策清单, §Ch1. 核心抽象, fact:fact#F5, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, §Ch2. 四条不变量, fact:pre, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件；"failures": []、"freeze_failures": []
- 反例: §Ch2 D-I2 — 用「记录只覆盖 reserved span 两端的整页、中间留洞」的 DTB 输入去证伪 `records_cover_mixed`，逐段链接在洞处返回 `ReservedSpanWithoutSource`，未能构造出被错误接受的反例。
- 核对范围: 9 个冻结代码文件按 scope 符号逐一对照；kernel_info.rs 与 misc.rs 按全量读；C 源 main.c/pre_init.c/pg_utils.c、fact、body §1–§2 与设计 5 个位置逐条核对。

SUBAGENT WORK END
