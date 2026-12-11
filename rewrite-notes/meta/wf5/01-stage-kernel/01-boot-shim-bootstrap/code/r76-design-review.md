<!-- wf5 {"body_sha": "f1dac756c6a224a8825979eb3bccbfc8f2dca488301a74231d425b33ef527662", "commit": "be1a4e78ac8675680d80e6c98fe4c1f27000860b", "dispatch": "ses_wf501bootcode76designc149095d99fc", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r76-80b8ac3e/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r76-80b8ac3e/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r76", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: fact:fact#F2, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — 依据: fact:fact#F5, body-ch12:§1.3, body-ch12:§2.2
- §Ch4. 衔接声明 OK — 依据: fact:fact#F3, fact:fact#非主线, body-ch12:§2.2

## Probes
- CE-01: PASS — evidence: 表：引擎机械层 9 文件代码集 failures=[]；非 test 代码无 std::/println!，crate 根 no_std 由各 crate 提供
- CE-02: PASS — evidence: 表：getinfo_kinfo 只出 E2BIG/EFAULT（C do_getinfo.c 同判据）；loader 的 ElfError 是引导内部错误并 halt，不是 OS-facing errno；无自造错误码
- CE-03: PASS — evidence: 表：机械层 failures=[]；通用层只见 PhysBytes/VirBytes/MemoryRegion 等语义类型，硬件名只留在 arch 实现与启动契约注释
- CE-04: PASS — evidence: 表：`Rc<|RefCell<` 仅 test_hooks（`#[cfg(test)]`）；misc 共享态用 AtomicBool/AtomicU64，BKL 临界区内无 sleep/schedule/IPC
- CE-05: PASS — evidence: 表：三档表 7 行（FileBytes/BootStorage/BootHandoffV1/RamAuthority/KinfoStruct/normalize_param_buf/run_self_boot），delta=0（本轮无代码改动）
- CE-06: PASS — evidence: 表：SUBTRACTION-TABLE 8 行；FileLoader 有两条生产实装加测试替身、ValidatedKernelImage/BootStorage 各封住一类非法态，无过渡实现或无主 TODO
- CE-07: PASS — evidence: [FileLoader](os/boot-shim/src/loader.rs)、[BootStorage](os/libs/minix-boot/src/boot_storage.rs)、[run_self_boot](os/kernel-image/src/bootface_common.rs)、[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 五标签齐；SAFETY 写明不变量建立者与物理前提
- CE-08: PASS — evidence: 表：测试-变异表 9 行；断言均为具名测试且期望值由被测代码外推导，本轮无测试改动
- 已豁免项: F-cbb008bef456、F-a7e8dcc1f1a1、F-c94f91ec00f1 按作者裁决保留，本轮未重报
- 未读懂处: 无；五节的设计断言都有代码落点，Ch4 的 UEFI 交接序在 uefi_helpers 与 ebs_pair 复核过
- 可删句: 无新增；FileBytes::into_owned 有生产调用点（load_dumpdtb_blob），不是死代码
- 回读: §Ch2 D-I4 的四处校验点与 lib.rs、run_self_boot 的调用点逐条对齐
- 结构判定: 五节与代码集无结构漂移；本轮无 P0/P1/P2

CE-05 三档表（C anchor / 档位 / 理由 / 备选 / verdict / delta）：

| 符号 | C anchor | 档 | 理由 | 备选 | verdict | delta |
|---|---|---|---|---|---|---|
| `FileBytes` | 无 C 对应 | 重设计 | 显式所有权，借用/堆两条腿在构造点可见 | `Cow` 被否（to_mut/make_mut 可静默把借用变成堆拷贝） | KEEP | 0 |
| `BootStorage` | pre_init 分散全局与 kinfo_t | 重设计 | 单所有者 + 已提交前缀，二次 fill 运行期拒绝 | 回到分散全局被否（没有统一的提交点） | KEEP | 0 |
| `BootHandoffV1` | 无跨镜像 wire | [ARCH] | 两个镜像各有 .bss，固定宽度与固定分区收住指针 | 直接传 KernelInfo 内存布局被否 | KEEP | 0 |
| `RamAuthority` | 无 C 对应 | 重设计 | 权威域比输入对象域窄，新增 InputObjectId 不自动成为权威 | 以 InputObjectId newtype 表示被否（封不住可命名的非法态） | KEEP | 0 |
| `KinfoStruct` | do_getinfo.c 的 sizeof(kinfo) | [ARCH] | 只留五个有仓内读者的字段加 4 B 零填充 | 整结构拷贝被否（把进程内布局暴露给用户态） | KEEP | 0 |
| `normalize_param_buf` | mb_set_param | 重设计 | 统一分词/拒绝/整条丢弃，十条可观察分歧入正文 §3.2.2 | 保留 C 的边写边删被否（重复键语义分裂） | KEEP | 0 |
| `run_self_boot` | 无直核自引导 C 对应 | [ARCH] | 两条直核面共用一份取件与载荷流程 | 每架构各写一份被否（载荷形状会漂） | KEEP | 0 |

CE-06 SUBTRACTION-TABLE（新增项 / 实现与调用点 / 封住的非法态或消除的重复 / 教学概念账 / verdict）：

| 新增项 | 实现/调用点 | 封住的非法态/消除的重复 | 教学概念账 | verdict |
|---|---|---|---|---|
| `FileLoader` | UefiFileLoader、UbootFileLoader 实装；loader.rs 两个装载入口 | 两条固件腿的取件差异不再复制成两份装载逻辑 | 取件来源与载荷处理分开 | KEEP |
| `FileBytes` | UEFI/U-Boot 的 read；into_owned 供 dumpdtb | 借用期背衬被覆盖；UEFI 未读进堆 | 字节所有权 | KEEP |
| `ValidatedKernelImage` | 唯一构造 KernelImage::validate；load_segments_into_phys_memory 只收它 | 未过重叠门的布局进入物理写 | typestate 闸 | KEEP |
| `BootStorage` | 三个 v1 发送侧与直核发送侧；report() | 半提交、二次 fill、脏标志 | 单所有者前缀 | KEEP |
| `BootHandoffV1` | 发送序列化与接收解码 | 跨镜像指针、分区错位 | 固定宽度 wire | KEEP |
| `RamAuthority` | 信封解码或直核实参；authority_has_source_record | 输入对象 tag 冒充 RAM 权威 | 权威域独立 | KEEP |
| `SourceRecord` | DtbMapOwned、UEFI serializer、audit_source_coverage | 投影字节无来源 | provenance 层 | KEEP |
| `KinfoStruct` | getinfo_kinfo | C 整结构暴露与无读者字段 | 载荷收窄 | KEEP |

CE-08 测试-变异表（test / mechanism / assertion / mutation）：

| test | mechanism | assertion | mutation |
|---|---|---|---|
| `test_load_segments_into_buffer_too_small_writes_nothing` | sanity 先于写 | 预填缓冲逐字节不变 | 把 copy 挪进校验循环则写出 0xAB，断言红 |
| `gated_loader_runs_gate_before_any_segment_write` | 布局闸先于段写 | 闸内读到 0xA5 sentinel | 闸移到 copy 之后则 sentinel 断言红 |
| `wire_source_decode_rejects_noncanonical_images` | 非规范 wire 拒绝 | decode 返回 None | 去掉 payload/规范零检查则返回 Some |
| `fill_modules_twice_is_refused` | 每族一次提交 | 二次 fill panic | 删 Option 守卫则不 panic，测试红 |
| `test_validate_requiring_sources_refuses_missing_authority` | 严格权威闸 | panic has no source records | 改走 None 宽松路径则不 panic |
| `dtb_unaligned_memory_range_without_a_whole_page_projects_to_nothing` | /memory 内向取整 | free 为空 | 按 C 的 roundup/rounddown 双独立则留下页，断言红 |
| `test_buffer_and_phys_loaders_share_segment_spans` | 两条 loader 共用 span 推导 | 输出逐字节相同 | 只改一条的 span 推导则字节比较红 |
| `test_kinfo_layout_frozen` | 32 B 布局冻结 | size 与 offset 断言 | 字段重排或换填充则 offset 断言红 |
| `arch_name_is_the_compile_target` | 生成 ARCH | 值等于编译目标 | 硬编码 i386 则断言红 |

与上轮 delta：本轮无代码改动；设计冻结后做全量复核，未发现与冻结设计或 C 锚点相背之处。

SUBAGENT WORK END
