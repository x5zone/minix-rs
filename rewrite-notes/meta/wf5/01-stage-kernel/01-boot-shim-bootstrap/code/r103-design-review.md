<!-- wf5 {"body_sha": "b2909173b161e40d9a19af0337fc0fcf1c8a98bf09586af7732aaa330161a76b", "commit": "a9398bd229dd1cc68b2b1629a257f225eaf36a67", "dispatch": "ses_wf501bootcode103design08da8075ace8", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r103-44535773/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r103-44535773/inputs/body-ch12-7e755af2.md": 1.0}, "role": "design-review", "round": "r103", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）
- CE-01: PASS — evidence: 表：机械层 failures 为空（9 个 os/**/*.rs 文件）；非 test 代码无 std::/println!，String/Vec 均经 alloc（[FileBytes](os/boot-shim/src/loader.rs) 的 Owned 用 alloc::vec::Vec）；std 只出现在 #[cfg(test)]。
- CE-02: PASS — evidence: 表：Error|errno|C anchor：E2BIG→Minix errno（copy_struct_to_caller，C do_getinfo.c）；EFAULT→Minix errno（同上）；WireSourceRecord::decode→None 失败关闭，无自造错误码；BootStorage 二次 fill→panic（内部不变量，非 errno）。
- CE-03: PASS — evidence: 表：机械层 failures 为空；通用层接口无 CR3/PTE/MSR/GIC/CSR 等硬件名，物理地址以 PhysBytes 表达（[BootReport](os/libs/minix-boot/src/boot_storage.rs)）；架构差异留在启动契约与架构实现。
- CE-04: PASS — evidence: 表：机械层 failures 为空；内核侧 [getinfo_kinfo](os/kernel/src/misc.rs) 在 BKL 下只读快照并走 copy_struct_to_caller，无 Rc/RefCell 跨 CPU；misc.rs 唯一的 RefCell 在 #[cfg(test)] test_hooks 内；共享状态用 Atomic/Mutex。
- CE-05: PASS — evidence: 表：[FileBytes](os/boot-shim/src/loader.rs)|[ARCH: C 无对应]|重设计|Cow 的 to_mut/make_mut 会让借用腿静默堆拷贝|换 Cow（作者已否决 F-a7e8dcc1f1a1）|PASS|delta 0；[BootStorage](os/libs/minix-boot/src/boot_storage.rs)|[ARCH: C 的分散全局]|改进|单所有者+提交前缀消灭半提交状态|保留 C 分散全局|PASS|delta 0；[RamAuthority](os/libs/minix-boot/src/memmap_source.rs)|[ARCH: C 无权威类型]|重设计|权威域窄于输入对象域|直接用 InputObjectId|PASS|delta 0（作者豁免 F-cbb008bef456）
- CE-06: PASS — evidence: 表：[FileLoader](os/boot-shim/src/loader.rs)|2 个实现（UEFI/U-Boot）+ 2 个调用点|消除两条取件腿的重复装载逻辑|取件抽象概念账|PASS；[BootStorage](os/libs/minix-boot/src/boot_storage.rs)|5 族 fill_* + report()|未提交/半提交不可表示|交接所有权概念账|PASS；[MapCounts](os/libs/minix-boot/src/boot_storage.rs)|fill_map_tables 单步提交|两表计数互换变成字段名错误|记账概念账|PASS；[RamAuthority](os/libs/minix-boot/src/memmap_source.rs)|input_object() 单向映射|作者裁定保留（F-cbb008bef456）|权威概念账|PASS；SUBTRACTION-TABLE：4 行数据 = 本单元 4 个被审抽象，无占位行，delta 0。
- CE-07: PASS — evidence: 五标签以 [BootStorage](os/libs/minix-boot/src/boot_storage.rs) 为金样本，引一段：「@semantic Single-owner staging for handoff tables/params; exposes only committed prefixes.」；[FileLoader](os/boot-shim/src/loader.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 同形；模块级 //! 均先讲职责与边界；unsafe 的 SAFETY 写明不变量由谁建立。
- CE-08: PASS — evidence: 表：test|mechanism|assertion|mutation|verdict：fill_map_tables_commits_each_family_with_its_own_count|双表独立提交|memmap=2、reserved=1|交换 MapCounts 字段即红|PASS；normalize_properties_hold_for_random_inputs|参数规约|随机输入下记录全可打印且键唯一|去掉 output_has_key 去重即红|PASS；wire_source_decode_rejects_noncanonical_images|wire 规范形|非规范镜像 decode=None|放宽 end_hi/标签校验即红|PASS；dtb_unaligned_memory_range_without_a_whole_page_projects_to_nothing|/memory 内向取整|无整页即丢弃且保留记录|改回 C 的独立取整即红|PASS；TEST-DELTA: +0（本轮无代码改动）。

## Verdicts
- §01-design.v4 OK — 依据: fact:fact#F1, fact:fact#F5, body-ch12:§1.1, body-ch12:§2.2
- §Ch1. 核心抽象 OK — 依据: fact:fact#F1, fact:fact#F5, body-ch12:§1.0, §01-design.v4
- §Ch2. 四条不变量 OK — 依据: fact:fact#F2, body-ch12:§1.2, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — 依据: fact:fact#F3, fact:fact#F4, fact:fact#非主线, body-ch12:§2.2, §01-design.v4
- §Ch4. 衔接声明 OK — 依据: fact:pre, body-ch12:§2.1, §Ch2. 四条不变量

## Probes
- 覆盖: 必读清单全部读毕；长文件分段读完（loader.rs 1788 行、kernel_info.rs 1582 行、misc.rs 5116 行、memmap_source.rs 4288 行）。
- 未读懂处: 无，所有必读文件与锚点均可定位。
- 可删句: 无，本轮未发现可删的句子。
- 回读: D-I2 的取整规则与 push_span/records_cover_mixed 对照两遍，一致。
- 结构判定: 五节设计位置都有对应代码落点，无缺行。
- delta: 本轮无代码或设计文本改动；三处作者豁免不重报。

SUBAGENT WORK END
