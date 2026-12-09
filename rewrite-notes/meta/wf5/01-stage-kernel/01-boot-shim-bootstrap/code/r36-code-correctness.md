<!-- wf5 {"body_sha": "7e83882385b82367d3701ccf8aa33999d4bf900ddfb6d86407e041c62b0697f2", "commit": "47ecfb1b8abc81f6c812b4734e88c6ec4bd1e92c", "dispatch": "ses_wf501bootcode36codec1d8f004725b0", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r36-32be51eb/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r36-32be51eb/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r36", "rules": "b384e408983c9ffe", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch2. 四条不变量 — validate_view 的内核镜像覆盖检查要求单个 memmap/reserved span 覆盖整段 [kern_phys_base, +kern_size)，而相邻 /memory 段是合法输入（同 crate 的 dtb_covers_conventional 就按并集判）：如 /memory=[0x8000_0000,+0x300_000)∪[0x8030_0000,+0x300_000) 且 kernel=[0x8020_0000,+0x200_000) 时并集已覆盖，covered 闭包两个 span 都不满足而 panic，合法布局被拒。 — 把 covered 换成按 base 排序的贪心并集遍历（或先合并相邻 span），与 dtb_covers_conventional 同口径。 — 依据: §Ch2. 四条不变量, body-ch12:§1.2
- [P3] §Ch3. 决策清单 — P-3 把 kinfo_payload 无信封时清零的 user_sp/freepde_start/vir_kern_start 统称「三个地址派生字段」，但 user_sp 是编译期常量 USER_STACK_TOP、freepde_start 恒为占位 0，只有 vir_kern_start 来自信封，且同句又说编译期常量保留，分类自相矛盾。 — 改为「三个地址字段：vir_kern_start 来自信封；user_sp 虽是常量，无信封时一并置零；freepde_start 恒为占位 0」，并同步 misc.rs 同段注释。 — 依据: §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照: fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch1. 核心抽象 OK — 对照: fact:fact#F1, fact:fact#F5, body-ch12:§1.3
- §Ch2. 四条不变量 OPEN — 依据: body-ch12:§1.2, fact:fact#F2
- §Ch3. 决策清单 OK — 对照: fact:fact#F3, body-ch12:§2.2
- §Ch4. 衔接声明 OK — 对照: fact:fact#非主线, body-ch12:§1.0

## Probes
- 反例: os/libs/minix-boot/src/kernel_info.rs:validate_view 的内核覆盖闭包按单 span 判，跨相邻 /memory 段的合法内核镜像会被 panic 拒绝。
- CE-01: PASS — evidence: 表：failures=[]；warnings=[CE-02, CE-05, CE-06, CE-08]（CE-01 不在其中）
- 范围疑问: 范围裁决文件里的 kernel_info.rs:ValidationLevel 与 misc.rs:getinfo_kinfo_payload 在代码中不存在（后者现名 kinfo_payload）；两文件已按全量审。

SUBAGENT WORK END
