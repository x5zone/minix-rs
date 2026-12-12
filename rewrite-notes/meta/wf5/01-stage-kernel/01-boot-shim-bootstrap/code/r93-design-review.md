<!-- wf5 {"body_sha": "7e42410c2ddb194c9f36f2b7fcda89f716f49ddb890cd16376795b085ead001c", "commit": "b1bf18bf8f7b432cc4526e9ea9b52579a62a948a", "dispatch": "ses_wf501bootcode93design3c816a857c16", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r93-e5c8ca66/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r93-e5c8ca66/inputs/body-ch12-ffb20015.md": 1.0}, "role": "design-review", "round": "r93", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F3, fact:fact#F5, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, §Ch3. 决策清单, fact:fact#F4, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：failures=[]，warnings 不含 CE-01；[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 与 [BootStorage](os/libs/minix-boot/src/boot_storage.rs) 所在 crate 根为 `#![no_std]`，除 `#[cfg(test)]` 外的分配全走 alloc。
- CE-02: PASS — evidence: syscall 错误只用 Minix errno（EINVAL/EBUSY/EPERM/E2BIG/EFAULT/ENOSYS，见 [kinfo_payload](os/kernel/src/misc.rs) 的调度面），启动侧拒绝用 [DtbMemMapError](os/libs/minix-boot/src/memmap_source.rs)、[decode](os/libs/minix-boot/src/handoff_v1.rs) 的内部枚举，未自造错误码。
- CE-03: PASS — evidence: 表：failures=[]，warnings 不含 CE-03；通用层 [BootReport](os/libs/minix-boot/src/boot_storage.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 只表达交接语义，UEFI/DTB 词只出现在启动契约的 [SourceRecord](os/libs/minix-boot/src/memmap_source.rs) 文档与 tag 常量。
- CE-04: PASS — evidence: 表：failures=[]；内核侧共享状态用 [SPROFILING](os/kernel/src/misc.rs) 的 AtomicBool/AtomicU64，`RefCell` 仅出现在 `#[cfg(test)] test_hooks`，无 `Rc` 跨 CPU。
- CE-05: PASS — evidence: §Ch3 P-1..P-8 每条带理由与代码落点，偏离项在 [BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs)、[BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs) 中有对应 `[ARCH: ...]` 或裁决注释；P-2/P-6-A/P-6-B 记录了被否决的备选（`From<InputObjectId>`、`Cow`、改 wire tag），delta 为三条作者裁决已固化进决策表。
- CE-06: PASS — evidence: [FileLoader](os/boot-shim/src/loader.rs) 有 UEFI/U-Boot 两个生产实现、测试替身与真实调用点；[ValidatedKernelImage](os/boot-shim/src/loader.rs)、[MapCounts](os/libs/minix-boot/src/boot_storage.rs)、[PlacementPool](os/kernel-image/src/bootface_common.rs) 分别封住未验证镜像、双表错配、三个地址参数错位三类非法态；代码集无 TODO/注释掉的实现。
- CE-07: PASS — evidence: [BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[BootReport](os/libs/minix-boot/src/boot_storage.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)、[FileLoader](os/boot-shim/src/loader.rs) 的 `@semantic/@c-anchor/@owner/@failure/@test` 五标签齐全；[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 模块首句写明“every boot leg shares”的职责。
- CE-08: PASS — evidence: [test_kinfo_layout_frozen](os/libs/minix-types/src/types/kinfo.rs)、[di1_wire_plain_fixed_width_round_trip_guard](os/libs/minix-boot/src/handoff_v1.rs)、[test_validate_requiring_sources_rejects_records_from_the_other_input](os/libs/minix-boot/src/kernel_info.rs)、[source_audit_rejects_a_free_span_without_a_memory_record](os/libs/minix-boot/src/memmap_source.rs)、[fill_modules_twice_is_refused](os/libs/minix-boot/src/boot_storage.rs) 均为真断言，并各自写明“哪个生产改动会让它变红”（删 `.min`、改 `<=`、去 authority 过滤等）。
- 未读懂处: 无；Ch1–Ch4 的每个落点都能在代码集里指认，`report()` 三标量与 authority 分离的边界也与调用点一致。
- 可删句: 无；Ch1.2 解释“两个类型为何不合并”的反例（第二份权威、校验退化为自洽）承担判据职责，建议保留。
- 回读: 对照 fact F1/F5、body-ch12 §1.1/§1.2/§2.2 与 main.c/pre_init.c 后重看，D-I1..D-I4 的发送/接收/跨镜像三面分工无冲突。
- 结构判定: 设计五节与代码集一一对应，无跨篇越界；Ch4 的 01/02 分界（`get_parameters` 与 `pg_*`、`head.S` 两个标签）与 C 源一致。

SUBAGENT WORK END
