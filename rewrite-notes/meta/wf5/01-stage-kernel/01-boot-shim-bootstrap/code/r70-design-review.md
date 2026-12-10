<!-- wf5 {"body_sha": "68adf71bbbbacb864254fa6d28c3b57b9b77881226a0e381bd1a58175c7176ba", "commit": "f5dc367a3d1fd96228c26d533d1398226f8d7221", "dispatch": "ses_wf501bootcode70design04656d6b28e5", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r70-02d44674/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r70-02d44674/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-review", "round": "r70", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch4. 衔接声明 — run_self_boot 的不可合成 halt 臂清单只列了六个，代码里还有第七个 DTB parse failed 臂（fdt_layout::validate 之后保留的防御分支：Fdt::new 失败再 say 并 halt），清单与代码的臂数不一致 — 把 DTB parse failed 补进该清单，或注明它与 container invalid 合并，使清单与 bootface_common 的十条 halt 臂对得上 — 依据: §Ch4. 衔接声明, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — 依据: §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch3. 决策清单 OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — 依据: §Ch1. 核心抽象, §Ch3. 决策清单

## Probes
- CE-01: PASS — evidence: 表：引擎开轮机械层 failures=[] 且 CE-01 无告警；九个代码集文件均无 std::/println! 的非 test 使用，minix-boot、minix-types、boot-shim 的 no_std 边界成立
- CE-02: PASS — evidence: 表：Error|errno|C anchor。EINVAL/EFAULT/E2BIG/ENOSYS/EBUSY/EPERM/ENOMEM/ENOENT 全部取自 crate::errno（minix3/include/errno.h）；[DtbMemMapError](os/libs/minix-boot/src/memmap_source.rs) 是启动期诊断枚举，不是 syscall 错误码
- CE-03: PASS — evidence: 表：引擎机械层 failures=[]；通用层 BootReport/BootHandoffV1/SourceRecord 接口无 CR3/PTE/MSR 一类硬件名，硬件机制留在 bootface 启动契约
- CE-04: PASS — evidence: 表：CE-04 机械层 PASS；os/kernel 非 test 代码无 Rc/RefCell（misc.rs 的 RefCell 在 cfg(test) 的 test_hooks 里），[getinfo_kinfo](os/kernel/src/misc.rs) 在 BKL 下只读快照
- CE-05: PASS — evidence: 表：Ch3 P-1..P-8 逐行核对三档标签、理由与落点；[BootHandoffV1](os/libs/minix-boot/src/handoff_v1.rs) 的固定宽度与 [BootStorage](os/libs/minix-boot/src/boot_storage.rs) 的 C 锚点和设计表一致
- CE-06: PASS — evidence: 表：[FileLoader](os/boot-shim/src/loader.rs) 有两个行为不同的生产实现（UefiFileLoader、UbootFileLoader）加 MockLoader 且都有真实调用点；[RamAuthority](os/libs/minix-boot/src/memmap_source.rs) 与 FileBytes、AddressDomain 为作者已裁决保留，无过渡实现或无主 TODO
- CE-07: PASS — evidence: 表：[BootReport](os/libs/minix-boot/src/boot_storage.rs) 与 [run_self_boot](os/kernel-image/src/bootface_common.rs) 的 @semantic/@c-anchor/@owner/@failure/@test 五标签齐全，模块级 //! 首句说明职责，unsafe 的 SAFETY 写明不变量由谁建立
- CE-08: PASS — evidence: 表：loader 的 gate-before-write 哨兵、kernel_info 的 should_panic 消息断言、[normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) 的容量门都是真断言，并在注释里给出会让它变红的变异
- 未读懂处: 无。设计里的 C 侧断言已逐条回到 main.c、pre_init.c、pg_utils.c 核对，Rust 侧断言已回到代码集核对
- 回读: Ch2 的 D-I2/D-I4 与 memmap_source 的 records_cover_mixed、handoff_v1_read 的 ram_authority 0/1 解码一致
- 结构判定: 五节位置与冻结设计一一对应，只有 Ch4 的 halt 臂清单一处记录级偏差

SUBAGENT WORK END
