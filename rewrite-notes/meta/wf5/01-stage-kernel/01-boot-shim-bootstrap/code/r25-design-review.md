<!-- wf5 {"body_sha": "34557e79ebd295922ab4fa4e95c65279a34e1ba6ad97bcf769ba89c5022fa11b", "commit": "7933d8c6151fb7d53d486663ae9201223b84a502", "dispatch": "ses_wf501bootcode25designac94b99138be", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r25-0a295ed5/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r25-0a295ed5/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r25", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — `KernelInfo::validate_view` 的步骤注释编号从「1.」直接跳到「4.」、末尾又出现两个「6.」，读者会误以为校验步骤缺号或重复 — 按实际执行顺序重编为连续的 1..6，或删掉序号改写成描述性小标题 — 依据: §Ch2. 四条不变量, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, body-ch12:§1.2
- §Ch1. 核心抽象 OK — 依据: §01-design.v4, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §01-design.v4, §Ch1. 核心抽象, fact:pre, body-ch12:§1.2
- §Ch3. 决策清单 OK — 依据: §01-design.v4, §Ch1. 核心抽象, fact:fact#F5, body-ch12:§2.2
- §Ch4. 衔接声明 OK — 依据: §01-design.v4, §Ch2. 四条不变量, fact:pre, body-ch12:§2.0

## Probes
- CE-01: PASS — evidence: 表：机械层 CE-01 无失败（failures=[]）；9 个代码集文件所属 crate 根均 no_std（boot-shim 为 cfg_attr(not(test), no_std)），非 test 代码无 std::/println!
- CE-02: PASS — evidence: 表：Error/errno/C anchor：E2BIG=7、EINVAL=22、EFAULT=14、EBUSY=16、ENOSYS=78、EPERM=1、ENOMEM=12、ENOENT=2，均见 minix3/sys/sys/errno.h；DtbMemMapError 是启动期内部类型，不冒充 errno
- CE-03: PASS — evidence: 表：机械层 failures=[]；唯一的硬件名是启动路径 bootface 注释里的 satp=0（启动契约），其余代码集文件无 CR3/PTE/MSR/GIC 等
- CE-04: PASS — evidence: 表：机械层 failures=[]；os/kernel 代码集无 Rc/RefCell，共享状态用 AtomicBool/AtomicU64，BKL 临界区无 sleep/schedule/IPC 候选
- CE-05: PASS — evidence: 表：RamAuthority|C 无对应|重设计|权威域窄于输入对象域|备选 newtype 已由作者豁免|PASS|delta 无变化；BootStorage|pre_init 分散全局与 kinfo_t|[ARCH]|单一所有者+已提交前缀|C 侧无此类型|PASS；memmap 按通路保留|pg_utils.c add_memmap/cut_memmap 与 4 GiB LIMIT|[ARCH]|消费者各自扣除|预裁剪单表|PASS；KinfoStruct|param.h kinfo_t 字段序|[ARCH]|GET_KINFO 收窄|整结构拷贝|PASS；delta：本轮代码集与冻结设计一致，无设计改动请求
- CE-06: PASS — evidence: 表：FileLoader|Uefi/Uboot 两实现+MockLoader+loader 泛型调用点|封住固件取件差异|教学账「取件抽象」|PASS；BootStorage|五条启动通路的 fill_* 调用|每族 Option 前缀封住未提交态|教学账「单所有者暂存」|PASS；MapCounts|fill_map_tables 与分类器|两表计数交换|无独立教学概念|PASS；ValidationLevel|validate_view 与宿主测试|两种 bool 的第四种非法组合|教学账「校验强度」|PASS。SUBTRACTION-TABLE 数据行 4 = 新增抽象 4
- CE-07: PASS — evidence: 表：五标签覆盖 KernelInfo/BootStorage/BootReport/FileLoader/run_self_boot；模块级 //! 首句说明职责；SAFETY 说明不变量由 ELF 迭代器、链接脚本与固件恒等映射建立
- CE-08: PASS — evidence: 表：test|mechanism|assertion|mutation|verdict：dtb_identical_memory_tuples_are_deduplicated_not_rejected|/memory 完全重复|投影一次、记录两条|去掉去重就红|PASS；source_audit_does_not_widen_a_firmware_prefix_record|前缀审计取整|原始范围不被外扩|统一外扩就绿|PASS；fill_map_tables_commits_each_family_with_its_own_count|两表提交|memmap=2、reserved=1|交换字段就红|PASS；gated_loader_runs_gate_before_any_segment_write|拷贝前布局门|门内目标仍是哨兵值|门后移就红|PASS
- 回读: pre_init.c 的 get_parameters 与 main.c 的 kmain 两段复制，对照 D-I4 与 fact#F1 逐条核对
- 结构判定: 五处设计位置与代码落点一一对应；唯一记录级问题见 Findings 的 P3

SUBAGENT WORK END
