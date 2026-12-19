<!-- wf5 {"body_sha": "83c44b46300c102b179f4c696d5ff233ddaddd9e222e260950b0f9218c631e31", "commit": "1533131e0c749b9a8ba0fccd767f9c9661d7384a", "dispatch": "ses_wf502highecode07design3498b071254a", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "os/qemu-tests/run_all.sh": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r07-12cfb18b/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r07-12cfb18b/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r07", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P3] §Ch1. 核心抽象 — 「摆放」与上游正文 §1.1 的「装载」指同一时刻，同一概念用了两个词，读者要在两处之间自行换算 — 统一改用「装载」（或与正文约定其一并全篇一致）
- [P3] §02-design.v4 — os/kernel-image/src/bootface.rs 末尾的「.bss assembly cells」段注释、bootface_a64.rs 中段的落地存储文档注释，后面都没有任何被注释项，是重构留下的孤立注释 — 删除这两处孤立注释
- CE-01: PASS — evidence: grep '#!\[no_std\]' os/kernel-image/src/main.rs os/kernel-image/src/gates.rs os/libs/minix-elf/src/lib.rs os/kernel/src/lib.rs 均命中；os/arch/src/lib.rs 用 #![cfg_attr(not(feature = "runtime-window"), no_std)]（合法写法）；std 只出现在 #[cfg(test)] 分支；build.rs 是宿主构建脚本，按判据不在目标范围
- CE-02: PASS — evidence: 表：ElfError（os/libs/minix-elf/src/lib.rs）→ 无 errno，启动期镜像解析失败 | PageSupportError（os/arch/src/arch/paging_ext.rs）→ 无 errno，启动期能力校验失败即 panic | ModuleReject（os/kernel-image/src/gates.rs）→ 无 errno，启动期诊断停机 | 自造错误码 0 个；三者都不跨 syscall 边界，本轮无新增 errno 映射，故无 C 锚点需求
- CE-03: PASS — evidence: 表：非 arch 代码的硬件名命中都在启动契约与 #[cfg(target_arch)] 实现/注释内（os/kernel/src/lib.rs 的 kmain 启动路径与 Paging 封装注释）；通用接口经 minix_arch 别名暴露，设备窗口经 device_window 间接；arch trait 自身与启动契约属豁免范围；minix-elf、minix-boot、kernel-image 与 boot_alloc 无硬件名命中
- CE-04: PASS — evidence: rg 'Rc<|RefCell<' os/kernel/src 命中只在 #[cfg(test)]（misc.rs test_hooks、syscall_device.rs MockPortIo）；BKL 临界区：idle() 在 idle_halt 前 bkl_unlock、唤醒后 bkl_lock（os/kernel/src/lib.rs），finish_and_restore 在 restore 前释放；共享状态由 BKL 串行化（SyncUnsafeCell），计数器用 AtomicU64/AtomicBool
- CE-05: PASS — evidence: 表：M-1..M-11 每行都有档位（保留/重设计/[ARCH]）、理由、C 源锚点、备选与否决、当前落点与 delta；M-5 的落点 [HugePages](os/arch/src/arch/paging_ext.rs) 有四个架构实现与真实调用点；M-11 给 C pg_identity 锚点与本轮标注口径；delta 列逐行写「相对上轮无变化」或「新增，回应 F-82e25ab2255e」
- CE-06: PASS — evidence: 表：HugePages | 4 个实现（x86_64/arm64/riscv64/mock）+ boot_policy 调用点 | 分离页大小能力与映射策略 | 教学账：能力/策略两概念 | PASS；PageSize | 构造只收 2 的幂且 ≥4 KiB、转 usize 可失败 | 封住非法页大小 | PASS；BootPageSupport | validate 拦下基页/物理上界/大小排序 | 校验集中一处 | PASS；BootWindows | 固定容量窗口 + check(phys_limit) | 取代 CheckedWindows token | PASS；SUBTRACTION-TABLE 数据行 4 = 本轮核对的新增抽象 4，无占位行；无主 TODO 0
- CE-07: PASS — evidence: [run_self_boot](os/kernel-image/src/bootface_common.rs) 带 @semantic/@c-anchor/@owner/@failure/@test 五标签；模块级 //! 首句说明职责与边界；SAFETY 注释写明不变量由谁建立（如 place_modules 对 memmap 全宽与 bump 独占的论证）
- CE-08: PASS — evidence: 表：[module_gate](os/kernel-image/src/gates.rs) 四类拒收与边界各有具名测试 | [linker_scripts_satisfy_boot_alignment_constraints](os/kernel/src/lib.rs) 对三份 .ld 的基址∈DRAM、2MiB 对齐与 ALIGN(0x200000) 断言 | BootAlloc resume/耗尽/坏游标 | PageSize 构造与 usize 往返 | minix-elf 截断/filesz>memsz | 变异：改基址、删 ALIGN、去掉一致性 guard 均变红 | J1/J2 的 check-layout L3c/L4/L5/L7/L9/L10 是手动断言（设计 Ch2 已声明口径），J3/J4 由 test-higher-half 载体覆盖

## Verdicts

- §02-design.v4 OK — fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch1. 核心抽象 OK — body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.3, body-ch12:§2.4, body-ch12:§2.5, body-ch12:§2.7
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.3, body-ch12:§2.5, fact:fact#F3

## Probes

- 未读懂处: 无；27 项必读文件全部读全
- 回读: 02-design.v4 的 J1–J4 与 body-ch12 §1.2 的 J1–J4 逐条对照，无矛盾
- 结构判定: 五节（总述、Ch1 索引、Ch2 不变量、Ch3 决策、Ch4 衔接）结构完整，Ch1 与 Ch2 不重复
- 证据口径: J1/J2 的 check-layout 断言是手动脚本，未接入 run_all.sh 或 CI；本轮按设计 Ch2 的声明记手动证据口径
- CE 判定: 八行均在 Findings 下给出，证据见各行

SUBAGENT WORK END
