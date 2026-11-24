DOC: 01-boot-shim-bootstrap.md
CHAPTER: 3
VERDICT: FAITHFUL

## 输入核对

摘要第 3 行 `INPUT-SHA256: b714a082c5bd76e45de909e48f4145f127a212f91ee4ec93b0751357fe6b413a`。

Replay: `cd /home/xzhao/github/minix-rs && sha256sum tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch3-ad3790cd.md` → `b714a082c5bd76e45de909e48f4145f127a212f91ee4ec93b0751357fe6b413a  tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch3-ad3790cd.md`，与摘要一致。

## 五条生产腿与五行主线

摘要第 11 行完整列出五条腿（x86_64 UEFI、aarch64 UEFI、riscv64 U-Boot shim、riscv64 `bootface`、aarch64 `bootface_a64`），并保留“前三跨镜像、后两直核”；切片第 15 行同文（“五条生产腿 = 三跨 + 两直核”）。摘要第 12 行的生产腿判据（主线 3 条加辅助/测试 2 条，直载测试链不计入）对应切片第 549 行；摘要第 13 行的 §3.1.1 接线状态（两条 UEFI 产线与 U-Boot shim 已接线，riscv64 UEFI shim 因编译器无 riscv64 UEFI 目标未接线，两个直核面分别为辅助/嵌入式形态与测试通道）对应切片第 64–68 行。

五行主线逐条在场：摘要第 20 行对应切片第 83 行（发送侧只构造 `BootReport<'_>`、借用 `BootStorage` 或调用方切片），第 21 行对应第 84 行（三条 v1 腿序列化进 `BootHandoffV1` 信封，两个直核腿跳过 wire），第 22 行对应第 85 行（v1 腿走 `decode_envelope` 加 `store_kernel_info`，直核腿走 `store_boot_report`），第 23 行对应第 86 行（构造唯一 `KernelInfo`，切片字段为 `&'static [T]` 指向 `.bss`），第 24 行对应第 87 行（两张表加 `SourceRecord`、`authority` 标明 DTB 或 UEFI 快照）。摘要第 25 行的“通道形态随交接形态变、载荷内容三形态一致、必须深拷进私有存储”对应切片第 93、95 行。

## 六个关键名字

摘要第 17–19 行给出全部六个：`BootReport<'_>`（六个切片字段加三个镜像跨度字段、不拥有载荷、`authority` 由调用点另传）、`BootStorage`（发送侧定长存储，被借用、跨镜像再序列化进 arena）、wire（`BootHandoffV1` 信封加六个分区）、arena（三条 v1 腿交接用的八页物理区）、`KernelInfo`（接收侧唯一进程内结构，切片指向 `.bss` 落地区）、`land_and_store`（深拷视图切片进 `.bss` 并构造 `KernelInfo`）。六条与切片第 19–24 行逐句对应，无一项缺失或改名。

## KernelInfo 10 字段

摘要第 38 行列出的十个名字与切片第 101 行完全一致：`memmap`、`reserved_regions`、`boot_modules`、`platform_sources`、`param_buf`、`source_records`、`authority`、`kern_virt_base`、`kern_phys_base`、`kern_size`。摘要第 39 行的 16 → 13 → 14 → 10 链条与切片第 105 行一致（13 去掉 `free_upper_idx`/`bootstrap_start`/`bootstrap_len`，14 加入 `authority`，v10 再删 `startup_objects`/`user_sp`/`kern_stack_top`/`syscall_entry`）。摘要第 40 行保留“22 是 C `kinfo_t` 累计退场数、不是本结构字段数”与六类关系台账（保留、改型、改名、升为字段、删除、新增），对应切片第 105、109–116 行。

## SourceRecord 11 字段

摘要第 56 行按四组列出全部 11 个字段：身份组 3 个（`id`/`local_source`/`snapshot_id`）、范围组 3 个（`range`/`address_domain`/`virtual_start`）、分类组 3 个（`kind`/`origin`/`input_object`）、固件原值组 2 个（`attribute`/`raw_type`）。切片第 299 行写“共 11 个字段，按四组读”，第 303–306 行给出同名分组，逐项吻合。摘要第 57 行的覆盖判据（free 表每字节须由 `kind = Memory` 记录解释、reserved 表须由 reservation 类记录解释、strict 门 fail-closed）对应切片第 310 行。

## 分配器换手

摘要第 62–67 行覆盖换手全链：C 的 6 页静态池与 `pg_alloc_page` 取 4KB 被映射数据页的区分（切片第 351 行）、6 页池搬到 64 位只够两个 PML4 槽且第三槽 `panic("no more pagetables")`（切片第 353 行）、`pt_alloc` 无参函数指针槽与 `BootAlloc` 从区间起点向上记 `used_bytes`（切片第 355、357 行）、一次 bump 池初始化加三次 `PT_ALLOC` 注册加一次 VM `PT_FREE` 归还钩子（切片第 359、363–365 行）、槽写一次且重写是 bug、C 两套池不可混与未注册归还钩子的泄漏后果（切片第 367 行）。摘要第 67 行的整段扣除口径 `consumed pages and remainder are both kernel-reserved` 与“所有启动模块字节（含 VM 自己）均算内核保留”对应切片第 371 行，保守截止点的代价对应第 375 行。

## 逐腿门链

摘要第 78 行的直核面链条与切片第 584 行逐项一致：`validate_requiring_sources` → `validate_before_tables` → `check_boot_postconditions` → `store_boot_report` → `boot_validate_and_prepare` → `kmain` 的 strict `validate` 与 `check_boot_postconditions` 复核。摘要第 79 行的 v1 接收面链条与切片第 585 行逐项一致：`validate_requiring_sources` → `check_boot_postconditions` → `resume_boot_pt_alloc` → `boot_validate_and_prepare` → `store_kernel_info` → `establish_boot_dm` → `jump_to_kmain` → `kmain` 复核，且不经过 `validate_before_tables`。摘要第 80–82 行的 `check_boot_postconditions` 只剩 `kern_virt_base > u32::MAX` 一条断言、`validate_view` 三档重叠检查、直核面发布前 authority 与记录 `input_object` 的绑定断言、五类错误落点，分别对应切片第 587、589 行。摘要第 74–77 行的 I3/I4 定义、两族包装调用次序相反、发布定义、按腿所有权（U-Boot shim 六类、UEFI 五类、直核面栈上六类）对应切片第 565–577 行。

Replay: `cd /home/xzhao/github/minix-rs && grep -n '只有 10 个字段\|共 11 个字段\|五条生产腿 = \|validate_before_tables\|consumed pages and remainder' tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch3-ad3790cd.md` → 命中第 15、101、299、371、549、584、585 行，摘要引用的字段数、生产腿判据与两条门链均能在切片同号行定位。

Replay: `cd /home/xzhao/github/minix-rs && grep -n '身份组\|范围组\|分类组\|固件原值组' tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch3-ad3790cd.md` → 命中第 303–306 行，字段名与摘要第 56 行逐项一致。

Replay: `cd /home/xzhao/github/minix-rs && grep -n '128 槽\|64 条\|47 条\|kern_virt_base > u32::MAX\|FreeSpanWithoutMemorySource' tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch3-ad3790cd.md` → 命中第 119、587、589 行，与摘要第 44、80、82 行一致。

## 非阻断观察

- 摘要第 65 行的“三次 `PT_ALLOC` 注册”沿用切片第 359 行的跨镜像腿口径；同句的限定“直核面没有 shim，只有接收镜像的一次注册”未复述，回查直核注册次数时需读切片。
- 摘要第 34 行把 §3.6 的直核形态矩阵结论放在“协议换代（§3.1）”小节下，属编排位置问题，不是事实错误。
- 摘要未收录 §3.2.3.1 的 wire 字节偏移与分区容量表，只保留 v10 的版本后果（摘要第 45 行）；属审计材料省略，不影响本次六项检查。

结论：五条生产腿、六个关键名字、`KernelInfo` 10 字段、`SourceRecord` 11 字段、分配器换手与逐腿门链全部在场且与切片一致，未发现阻断级缺漏或错误。VERDICT: FAITHFUL
