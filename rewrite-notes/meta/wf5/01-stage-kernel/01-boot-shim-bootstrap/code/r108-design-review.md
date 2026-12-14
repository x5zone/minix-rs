<!-- wf5 {"body_sha": "4b8f2af7f04906b72af9bf8f3dd1a1cfbeb1e534ff008f8bae37b965411c948b", "commit": "1f5520d7e12fd4ea7d40d239b590b0f626857e4c", "dispatch": "ses_wf501bootcode108design75bd16a82b09", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r108-1650184f/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r108-1650184f/inputs/body-ch12-7e755af2.md": 1.0}, "role": "design-review", "round": "r108", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch4. 衔接声明 — Ch4 把直核辅助面的 DTB 几何/halt 臂与两处 bump 重叠 assert 的测试范围指到 `01-test-scope.txt`，但该文件只有 crate 级条目、没有这些臂的记录（其 kernel-image 行也仍写「无宿主测试目标（bin-only）」，与现有宿主可测的 `kernel_image_gates` lib 不符） — 最小修法：更新 `01-test-scope.txt` 的 kernel-image 行并把不可稳定合成的臂登记进去，或把 Ch4 改为指向实际记录处（QEMU 脚本注释 / `01-qemu-scope.txt`）。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, fact:fact#F1, fact:fact#F2
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象, fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch2. 四条不变量, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch3. 决策清单, fact:fact#F4, fact:fact#非主线, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch4. 衔接声明, fact:fact#F3, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：failures=[]（代码集 9 个 os/**/*.rs）；非 test 代码无 std::/println!，[KinfoStruct](os/libs/minix-types/src/types/kinfo.rs) 与 [BootStorage](os/libs/minix-boot/src/boot_storage.rs) 只用 core/alloc。
- CE-02: PASS — evidence: 表 Error|errno|C anchor：KcallResult::Ok(EINVAL/E2BIG/EFAULT/EBUSY/ENOSYS/EPERM/ENOMEM)|minix3 errno 集|do_getinfo.c（[getinfo_kinfo](os/kernel/src/misc.rs)）；boot 内部错误枚举不跨 ABI，不自造 errno。
- CE-03: PASS — evidence: 表：failures=[]（机械层）；通用层接口只表达 OS 语义，[run_self_boot](os/kernel-image/src/bootface_common.rs) 属启动契约，[BootReport](os/libs/minix-boot/src/boot_storage.rs) 只谈 memmap/reserved/平台描述源。
- CE-04: PASS — evidence: 表：failures=[]；os/kernel 生产路径无 Rc/RefCell（[getinfo_kinfo](os/kernel/src/misc.rs) 在 BKL 调用面内只做快照拷贝，无 sleep/schedule/IPC），minix-boot 侧 [BootStorage](os/libs/minix-boot/src/boot_storage.rs) 是单线程启动期的单一所有者。
- CE-05: PASS — evidence: P-1..P-9 每条有决策/理由/落点，争议项 P-2、P-6-A、P-6-B 写了备选与否决；[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) 的 [ARCH] 与 @c-anchor 和设计一致；与上轮 delta：全量重判，无增量行。
- CE-06: PASS — evidence: SUBTRACTION-TABLE 数据行：FileLoader|UEFI/U-Boot/mock 三实现+loader 调用点|消除两套取件代码|取件抽象|PASS；BootStorage|五族 fill_*+生产发送面|消除槽位/长度半提交态|单所有者|PASS；BootReport|发送/接收共用校验体|消除第二份字段副本|借用视图|PASS；RamAuthority|两变体+校验/授权调用点|作者豁免 F-cbb008bef456|—|WAIVED；FileBytes|Borrowed/Owned 两条取件腿|作者豁免 F-a7e8dcc1f1a1|—|WAIVED；AddressDomain::Virtual|wire 保留值|作者豁免 F-c94f91ec00f1|—|WAIVED。
- CE-07: PASS — evidence: 五标签覆盖 [BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[BootReport](os/libs/minix-boot/src/boot_storage.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs)、[FileLoader](os/boot-shim/src/loader.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)；SAFETY 写明不变量由谁建立（[load_segments_into_phys_memory](os/boot-shim/src/loader.rs) 以 ValidatedKernelImage 票据为证）。
- CE-08: PASS — evidence: TEST-DELTA: 0（全量轮）；表 test|mechanism|assertion|mutation|verdict：fill_modules_twice_is_refused|一次提交|二次 fill panic|去掉 assert 即红|PASS；wire_source_decode_rejects_noncanonical_images|wire 规范形|非规范字段被拒|删任一 if 即红|PASS；test_load_boot_modules_into_trims_elf_to_file_end|P-9 裁剪|ELF 模块 len==0x1800、非 ELF 保留全长|用最后一个 phdr 代替 max 即红|PASS；test_validate_requiring_sources_does_not_borrow_another_inputs_coverage|权威过滤|别的输入覆盖也不算|传 None 即红|PASS。
- 回读: 20 个必读文件全量读完；CE-01/03/04 引引擎机械表，CE-02/05/06/07/08 为语义判定。
- 结构判定: 设计五节与 9 个代码文件的落点一致；唯一记录级问题是 §Ch4 的 test-scope 指路。
- 未读懂处: 无。

SUBAGENT WORK END
