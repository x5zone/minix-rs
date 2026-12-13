<!-- wf5 {"body_sha": "25c92f0bb6decb6d910a1078e6fc35c323dfa732d659564941aad826ab6ea6fe", "commit": "737e78ad4fb7ee8a9d0b4651b0cdb919609282d4", "dispatch": "ses_wf501bootcode98design150e4394e85a", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r98-0aa777cf/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r98-0aa777cf/inputs/body-ch12-ffb20015.md": 1.0}, "role": "design-review", "round": "r98", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F5, body-ch12:§1.2
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, §Ch3. 决策清单, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch1. 核心抽象, §Ch3. 决策清单, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch4. 衔接声明, fact:fact#F4, body-ch12:§1.3
- §Ch4. 衔接声明 OK — §Ch2. 四条不变量, fact:pre, body-ch12:§1.0

## Probes
- CE-01: PASS — evidence: 表：failures=[]；[FileLoader](os/boot-shim/src/loader.rs) 的 `std::` 全部落在 `#[cfg(test)]` 模块内，生产路径只用 `alloc`；crate 根的 `#![no_std]`（boot-shim 为 `cfg_attr(not(test), no_std)`）见代码集外文件，按正文说明记录
- CE-02: PASS — evidence: 表：failures=[]；[getinfo_kinfo](os/kernel/src/misc.rs) 的拒绝值只取 `crate::errno`（EINVAL/EFAULT/E2BIG），C anchor: do_getinfo.c 的 E2BIG 前置检查与 default→EINVAL；boot 侧 DtbMemMapError/ElfError 是 boot 内部 fail-closed，不对外映射 errno
- CE-03: PASS — evidence: 表：failures=[]；判据范围内无 CR3/CR4/TSS/PTE/MSR/GIC/CSR/EFER/IDT/IOAPIC 机制名；[machine_record](os/kernel/src/misc.rs) 的 `apic_enabled` 是 C ABI 记录字段，[run_self_boot](os/kernel-image/src/bootface_common.rs) 的 `satp` 注释属启动契约豁免
- CE-04: PASS — evidence: 表：failures=[]；内核侧无 `Rc`/`RefCell`，唯一的 `RefCell` 在 [test_hooks](os/kernel/src/misc.rs) 的 `#[cfg(test)]`；getinfo 一族经 [dispatch_getinfo](os/kernel/src/misc.rs) 在 BKL 内运行，[profile_clock_hook](os/kernel/src/misc.rs) 用 `BklSection::assume_held`，临界区内无 sleep/schedule/IPC
- CE-05: PASS — evidence: 表：[FileBytes](os/boot-shim/src/loader.rs) | C 无 | 保留（作者裁决）| 防止 Cow 静默堆拷贝 | 换 `Cow`（已否决）| PASS | delta: 设计补 P-6-A 行；[RamAuthority](os/libs/minix-boot/src/memmap_source.rs) | C 无 | `[ARCH]` 重设计 | 权威域窄于输入对象域 | 合并/加 From（已否决）| PASS | delta: P-2 收紧为闭合枚举；[SourceRecord](os/libs/minix-boot/src/memmap_source.rs) | pre_init.c 记账 | `[ARCH]` 重设计 | 投影必须可解释 | 只留投影表 | PASS
- CE-06: PASS — evidence: SUBTRACTION-TABLE 6 行：[FileLoader](os/boot-shim/src/loader.rs) | UEFI 与 U-Boot 两实现 + 两条装载调用点 | 合并两腿取件差异 | 设计 P-6 | PASS；[ValidatedKernelImage](os/boot-shim/src/loader.rs) | 一个构造者、物理装载唯一入口 | 未校验镜像不可传给物理装载 | P-6 | PASS；[BootStorage](os/libs/minix-boot/src/boot_storage.rs) | 五族 `fill_*` + `report()` | 半提交态不可表示 | P-5 | PASS；FileBytes/RamAuthority/AddressDomain::Virtual 三条按作者豁免记入 P-6-A/P-6-B/P-2，不另算抽象；无注释掉的代码、无 TODO
- CE-07: PASS — evidence: 五标签覆盖 [BootStorage](os/libs/minix-boot/src/boot_storage.rs)（@semantic/@c-anchor/@owner/@failure/@test）、[run_self_boot](os/kernel-image/src/bootface_common.rs)、[FileLoader](os/boot-shim/src/loader.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)；金样本：`BootStorage` 的 @failure 写「Double fill/commit-order violation and over-capacity both panic」，与 `fill_*` 的 assert 一致；wire 形状另有 [WireSourceRecord](os/libs/minix-boot/src/handoff_v1.rs) 的布局守卫与 plain round-trip 测试
- CE-08: PASS — evidence: 测试表：[gated_loader_runs_gate_before_any_segment_write](os/boot-shim/src/loader.rs) | gate 先于任何段写入 | 在 gate 内断言目标页仍为 0xA5 | 把 gate 移到 copy 后即红；[fill_map_tables_commits_each_family_with_its_own_count](os/libs/minix-boot/src/boot_storage.rs) | 两表各自提交计数 | memmap=2/reserved=1 不等长 | 交换 MapCounts 字段即红；[source_audit_does_not_widen_a_firmware_prefix_record](os/libs/minix-boot/src/memmap_source.rs) | 前缀记录不向外取整 | 半页记录必须报 ReservedSpanWithoutSource | 给前缀套 outward 即红；[normalize_properties_hold_for_random_inputs](os/libs/minix-boot/src/boot_params.rs) | 逐条容量与非重复键 | 300 组随机输入 | 去掉整条丢弃或键去重即红
- 未读懂处: 无——五节的每句契约都能在代码集内落到符号（含 C 侧 add_memmap 的独立取整与 kinfo 保留字段顺序）
- 可删句: 无必须删的句子；注释与设计各自带独立信息，重复只出现在测试断言层，归 test-audit 口径
- 回读: Ch1→§1.1/§2.2、Ch2→§1.2、Ch3→§2.2、Ch4→§1.0；正文 §1.2 的 I1–I4 与设计 D-I1–D-I4 两组编号独立，未互相冒用
- 结构判定: 五节与代码集一一对应；D-I1（wire 固定宽度 + 布局守卫 + round-trip）、D-I2（来源覆盖审计与审计取整）、D-I3（单所有者与一次提交）、D-I4（校验先于消费及两级 gate）均可指认，无设计-代码冲突
- 与上轮 delta: 本轮设计文本含 P-6-A/P-6-B 两行与 P-2 的闭合枚举说明，承接作者已豁免的三条 finding；代码侧 FileBytes 无变异 API、AddressDomain::Virtual 为 tag 1 保留值、RamAuthority 无 From/from_tag，三处与设计逐字对应，未发现新偏离

SUBAGENT WORK END
