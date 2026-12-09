<!-- wf5 {"body_sha": "cc7218639fa45d2eae78eee392749985759e129c0647df4f3ddb5353790ce32e", "commit": "c81ff5097aa70204a0fc0fafd95da4c7a092edcd", "dispatch": "ses_wf501bootcode32designff1f24a3e36f", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r32-c55cd23f/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r32-c55cd23f/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r32", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- CE-02: PASS — evidence: 表：Error | errno | C anchor：`EINVAL`/`EFAULT`/`E2BIG`/`EBUSY`/`ENOSYS`/`ENOENT`/`EPERM` → `crate::errno`（Minix3 `errno.h`）← `minix3/minix/kernel/system/do_getinfo.c`、`do_trace.c`、`do_sprofile.c`；[dispatch_getinfo](os/kernel/src/misc.rs) 不自造错误码，启动期 `DtbMemMapError`/`ElfError` 只 fail-closed。
- CE-03: PASS — evidence: 表：机械层 CE-03 PASS；通用层只表达 OS 语义：[BootReport](os/libs/minix-boot/src/boot_storage.rs) 是区间/标量视图，[SourceRecord](os/libs/minix-boot/src/memmap_source.rs) 是来源身份；CR3/PTE/MSR 等硬件名只出现在 arch 层与启动契约（boot-shim/bootface）。
- CE-04: PASS — evidence: 表：机械层 CE-04 PASS（`os/kernel` 无 `Rc<`/`RefCell<`）；[dispatch_update](os/kernel/src/misc.rs) 的 BKL 区间只做进程/特权表交换与 `vm_swap_requestor` 重锚，无 sleep/schedule/IPC。
- CE-05: PASS — evidence: 表：`[BootStorage](os/libs/minix-boot/src/boot_storage.rs) | C: pre_init 分散暂存 + kinfo_t | 重设计 [ARCH] | 单所有者、fill 与提交一步完成 | 备选：分散全局（否决：半提交态可表示） | PASS | delta：本轮重审未改决策`；`[FileBytes](os/boot-shim/src/loader.rs) | C: 无对等物 | 重设计 | 借用/拥有两腿的归属合同留在构造点 | 备选：Cow（否决：to_mut/make_mut 静默堆拷贝） | PASS | delta：无`。
- CE-06: PASS — evidence: 表：SUBTRACTION-TABLE 本轮无新增抽象提案（代码冻结），零数据行不是占位行；现有 [FileLoader](os/boot-shim/src/loader.rs) 有 UEFI/U-Boot 两个行为不同的实现加测试替身，[ValidatedKernelImage](os/boot-shim/src/loader.rs) 由 `validate` 唯一构造，[BootStorage](os/libs/minix-boot/src/boot_storage.rs) 用提交位消除半提交态；无过渡实现/注释代码/无主 TODO。
- CE-07: PASS — evidence: 五标签覆盖：[FileLoader](os/boot-shim/src/loader.rs):142、[BootStorage](os/libs/minix-boot/src/boot_storage.rs):87、[BootReport](os/libs/minix-boot/src/boot_storage.rs):283、[run_self_boot](os/kernel-image/src/bootface_common.rs):329、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs):24 均带 @semantic/@c-anchor/@owner/@failure/@test；SAFETY 说明不变量由 `ValidatedKernelImage` 的门与固件恒等映射建立。
- CE-08: PASS — evidence: 表：`gated_loader_runs_gate_before_any_segment_write | 门先于写入 | 门内读 0xA5、写后 0x00 | 把 gate 移到 load 后即红`；`source_destination_overlap_stops_before_any_segment_write | 源/目标重叠 | validate 触发 panic | 删重叠检查则 Err 断言红`；`test_validate_requiring_sources_rejects_records_from_the_other_input | 权威过滤 | should_panic "has no source records" | 传 None 即绿`；`wire_source_record_round_trips_a_128_bit_end | 128 位末端 | end_hi=1 往返相等 | 丢 end_hi 即红`；`fill_map_tables_commits_each_family_with_its_own_count | 双表独立计数 | memmap=2/reserved=1 | 交换计数即红`。
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F5, body-ch12:§1.0
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F5, body-ch12:§1.1, body-ch12:§1.3
- §Ch2. 四条不变量 OK — §Ch1. 核心抽象, §Ch3. 决策清单, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch4. 衔接声明, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §Ch2. 四条不变量, §Ch3. 决策清单, fact:fact#F3, body-ch12:§2.1

## Probes
- CE-01: PASS — evidence: 表：机械层 CE-01 PASS（failures=[]；代码集 9 文件）；非测试代码仅 core/alloc，无 std::/println!。
- 未读懂处: 无；20 项必读全部读到文件末尾，长文件分段读完。
- 回读: `kmain` 接收段（main.c）与 i386 `pre_init.c` 对照后重读 D-I1/D-I4，未发现分歧。
- 结构判定: 设计四节与代码落点一一对应，每个符号引用均可解析。
- 可删句: 无；Ch1 的 [ARCH] 括注承载 C 的 4 GiB 截断对照，删掉会丢事实。
- C 对照: i386/earm `pg_utils.c` 的 `LIMIT 0xFFFFF000` 与设计所述 4 GiB 截断一致。
- 减法表: SUBTRACTION-TABLE 本轮无新增抽象提案；现有抽象均非占位行。

SUBAGENT WORK END
