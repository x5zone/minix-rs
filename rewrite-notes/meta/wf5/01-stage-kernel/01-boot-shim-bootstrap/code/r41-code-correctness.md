<!-- wf5 {"body_sha": "a25d36049844657622cf8b35ce46979d166de1f43615ef836d471628b7851e82", "commit": "6e3b2c847c09b29eaed736fcdd76e3251b0d5c50", "dispatch": "ses_wf501bootcode41codec36b815ff579f", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r41-1b0452a5/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r41-1b0452a5/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r41", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — ParamStats::dropped 的文档写明容量门关闭后「malformed or duplicate records are still rejected instead」，但 normalize_param_buf 在 dropped 门之后才做重复键检查，门关闭后出现的重复键实际计入 dropped（例：normalize_param_buf(b"A=1\0BBBBBBBBBBBBBBBBBBBB=2\0A=2", &mut [0u8; 24]) 返回 dropped=2、rejected=0，按文档语义应为 dropped=1、rejected=1） — 把 output_has_key 检查移到 dropped 门之前，或把 ParamStats::dropped 的括注改成「重复键也计入 dropped」
- 反例: os/libs/minix-boot/src/boot_params.rs:normalize_param_buf 在容量门关闭后把重复键 A=2 计入 dropped，与 ParamStats::dropped 文档承诺的 rejected 口径相反；只影响统计计数，不影响缓冲区内容。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F3, body-ch12:§1.3
- §Ch4. 衔接声明 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:pre, fact:fact#F4, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：failures: []
- CE-03: PASS — evidence: 表：failures: []
- CE-04: PASS — evidence: 表：failures: []
- CE 表其余项: warnings 为 CE-02/CE-05/CE-06/CE-08（CE-08 标 REPORT），failures 为空；CE-05/06/08 的语义判定归 design-review。
- 范围疑问: 01-code-scope.txt 列出的 ValidationLevel、as_report、getinfo_kinfo_payload 已不在代码中（现为 validate_view 的两级参数与 kinfo_payload），按裁决对 kernel_info.rs、misc.rs 全量审。
- 结构判定: 设计五节的陈述逐条与代码对位（kernel_info 校验体、memmap_source 投影与审计、handoff_v1 编解码、boot_storage 提交位、loader 两装载器、boot_params 分词），未发现 P0/P1/P2 反例。
- 可删句: kernel_info.rs 的 KernelInfo 在 report 字段前堆叠了多段旧字段注释，rustdoc 会把它们全部挂到 report 上；不影响事实正确性，未判 finding。

SUBAGENT WORK END
