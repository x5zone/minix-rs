<!-- wf5 {"body_sha": "2a55737c4112c7a98a0077b24ad6fac7b8125163119aec850c8ca2eec93b631c", "commit": "038f28427896e207a40c45b02db2edbea7cbc15e", "dispatch": "ses_wf501bootcode75designce9d1f64a4ac", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r75-e0010230/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r75-e0010230/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r75", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — 依据: fact:fact#F1, body-ch12:§1.1, §Ch1. 核心抽象
- §Ch2. 四条不变量 OK — 依据: fact:fact#F2, body-ch12:§1.2, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — 依据: fact:fact#F3, body-ch12:§1.3, §Ch4. 衔接声明
- §Ch3. 决策清单 RESOLVED — F-0e9c4f62cceb — "`os/kernel-image/src/bootface_common.rs` 的 `run_self_boot`（riscv64/aarch64 直核面）"
- §Ch3. 决策清单 RESOLVED — F-43e590db63db — "`os/libs/minix-boot/src/boot_storage.rs` 的 `BootStorage`"

## Probes
- CE-01: PASS — evidence: 表：failures=[]、freeze_failures=[]；warnings 只列 CE-02/CE-05/CE-06/CE-08（REPORT/警告项），无 FAIL
- 删法: §Ch3. 决策清单 / os/libs/minix-boot/src/boot_storage.rs:BootStorage — 核过 boot_modules()（report() 与 uefi_helpers.rs 的模块装载调用两个读者，内联只会把同一行切片表达式复制到两处，净删为零）、MapCounts（双表一次提交的命名返回，退成 (usize, usize) 会把字段交换降级为位置错位）、ParamStats（bytes/rejected/dropped 三个字段各有生产读者）、FileBytes（作者裁决 P-6-A）、RamAuthority/AddressDomain（作者裁决 P-2/P-6-B，已豁免）；没有可整块删除且语义覆盖不减的层
- 对账: §Ch3. 决策清单 — P-1 至 P-8、P-6-A/P-6-B 的当前落点逐条对到代码：WIRE_MEMMAP_CAP=128、WIRE_RESERVED_CAP=256、WIRE_SOURCE_RECORD_SIZE=72、KinfoStruct=32 B、PARAM_BUF_CAP=1024，无占位、无漏记的契约级抽象
- 回读: §Ch2. 四条不变量 — D-I1/D-I2/D-I3/D-I4 的落点（handoff_v1 布局断言、memmap_source 审计、BootStorage 单次提交、arch_boot_finish/kmain 校验顺序）逐条在代码里找到，未发现设计-代码漂移

SUBAGENT WORK END
