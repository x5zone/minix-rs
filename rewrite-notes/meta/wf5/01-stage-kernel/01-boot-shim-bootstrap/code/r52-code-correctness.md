<!-- wf5 {"body_sha": "cdd4ed1eccff839684618bdb9dd90a47c888f5cdbb2646dd7f48cf63ed4d6923", "commit": "5647e213cd12368eeb851bd08e59ef3d6c64d8a0", "dispatch": "ses_wf501bootcode52codecb22a28269a63", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r52-1d8aba28/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r52-1d8aba28/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r52", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch3. 决策清单, fact:fact#F5, body-ch12:§2.2
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch3. 决策清单, fact:fact#F5, body-ch12:§1.3
- §Ch2. 四条不变量 OK — §Ch1. 核心抽象, §Ch3. 决策清单, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch4. 衔接声明, fact:fact#F4
- §Ch4. 衔接声明 OK — §Ch2. 四条不变量, §Ch3. 决策清单, fact:fact#F3, body-ch12:§2.3

## Probes
- CE-01: PASS — evidence: 表：failures=[]，freeze_failures=[]，warnings=[CE-02, CE-05, CE-06, CE-08]；CE-01 未列入任何失败/警告/freeze 项，9 个代码文件放行。
- 反例: os/kernel/src/lib.rs:1862 — kmain 入口对全局副本重跑 validate_requiring_sources + check_boot_postconditions，对位设计 D-I4「所有引导形式的共同终点」，例证未缺席，不构成 finding。
- 回读: minix3/minix/kernel/arch/i386/pg_utils.c:99-100 — add_memmap 先 roundup(addr) 后 rounddown(len) 相互独立，复核 D-I2 的 ARCH 注记 [0x1001,0x2001)→[0x2000,0x3000) 成立；Rust push_span 以 rounddown(addr+len) 收尾，整段丢弃，与设计声称一致。
- 回读: minix3/minix/include/minix/param.h:27-43 — freepde_start < user_sp < vir_kern_start < nr_procs < nr_tasks < release < version 的字段序，复核 P-7「保持 C 相对次序」与 kinfo.rs 的 48 B 布局一致。
- 核对范围: 必读集全量覆盖（brief、L0、code-review、code-excellence、设计、fact、body-ch12、两份 C 源、九份 Rust 代码）。逐条核对：Ch1 三数据一衔接与 BootReport 九字段/kern 三标量/权威分工；Ch2 D-I1–D-I4 对 handoff_v1 固定宽度布局守卫、memmap_source 的 reg 整元组拒绝与分类取整审计、boot_storage 单所有者/一次 fill、kernel_info 的 validate_view 两级与 authority_has_source_record；Ch3 P-1–P-8 与 P-6-A/B 的容量常量、RamAuthority 闭合枚举、FileBytes、AddressDomain tag 1 保留值、GET_KINFO 48 B 与 normalize_param_buf；Ch4 的 EBS 分类/serialization/kmain 终点与 pre_init/head.S 的 01/02 分工。所有具体数值与符号锚点均可在落点代码中逐一指认，未找到设计-代码偏离。
- 已豁免项未重报: F-cbb008bef456 / F-a7e8dcc1f1a1 / F-c94f91ec00f1 所涉 P-2/P-6-A/P-6-B 现状已分别落在闭合枚举 RamAuthority、显式 FileBytes、AddressDomain tag 1 保留值上，不再作为 finding。

SUBAGENT WORK END
