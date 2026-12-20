<!-- wf5 {"body_sha": "9d7c803688c784a3587727bd0469382b6a5799946669b0405c18808cfc34da20", "commit": "9390a30a5472ff4055ae698103ebc49589e54ba9", "dispatch": "ses_wf502highecode46design78bb8f790d63", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r46-6e611bdc/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r46-6e611bdc/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r46", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch2. 四条不变量 — 窗口校验段称校验后「直接读 as_slice()」，但 [BootWindows](os/kernel/src/lib.rs) 没有该方法，代码实际用 [windows](os/kernel/src/lib.rs) 迭代器（iter().flatten()）读取已登记窗口，与本设计后文 §Ch2 的 windows() 写法也矛盾。 — 把 as_slice() 改为 windows()。 — 依据: §02-design.v4, §Ch1. 核心抽象

## Verdicts
- §02-design.v4 OK — §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — §02-design.v4, fact:pre
- §Ch2. 四条不变量 OPEN — 依据: §02-design.v4, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — §02-design.v4, body-ch12:§2
- §Ch4. 衔接声明 OK — §02-design.v4, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：机械层 failures=[] 且 warnings 不含 CE-01；非 test 代码无 std::/println!，os/kernel、os/libs/minix-elf、kernel-image（gates 库与 bin）的 crate 根均为 #![no_std]，#[cfg(test)] 例外显式。
- CE-02: PASS — evidence: 表：Error | errno | C anchor：代码集无对外 errno 面，也没有自造错误码；PageSupportError、ElfError、PageTableError 都是启动期内部错误枚举，不经 syscall 边界，本轮无新增 errno 映射。
- CE-03: PASS — evidence: 表：机械层 failures=[] 且 warnings 不含 CE-03；通用层接口（HigherHalf、KernelInfo、bootface 流程）不出现 CR3/PTE/MSR/GIC/CSR 等硬件机制名，硬件名只出现在 os/arch 实现与启动契约的注释里。
- CE-04: PASS — evidence: 表：机械层 failures=[] 且 warnings 不含 CE-04；内核代码无 Rc/RefCell，BootAlloc 用 AtomicU64，BKL 临界区内无 sleep/schedule/IPC（idle 在释放 BKL 之后才 halt，唤醒后重新加锁）。
- CE-05: PASS — evidence: 表：M-1..M-11 每行都有 档位（保留/重设计/[ARCH]）、C 源锚点、理由、备选与否决、当前落点、delta；M-4 的派生栈顶对应 derive_kern_stack_top，M-10 的 resume 单入口对应 boot_alloc 的 resume/snapshot，delta 列写明相对上轮变化。
- CE-06: PASS — evidence: 表：新增项 | 实现/调用点 | 封住的非法态 | 教学概念账 | verdict（SUBTRACTION-TABLE 4 行见下）：HugePages::split_huge 有 x86_64/arm64/riscv64 与 MockPaging 四实现、arch/boot.rs 调用点；PageSize 只接受 2 的幂且 ≥4 KiB；BootPageSupport 把能力快照与映射策略分开；PlacementPool 防三个相邻 u64 的角色互换；无过渡实现、无注释掉的代码、无无主 TODO。
- CE-07: PASS — evidence: 表：模块级 //! 与五标签覆盖：[run_self_boot](os/kernel-image/src/bootface_common.rs) 带 @semantic/@c-anchor/@owner/@failure/@test；[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 同五标签；[HugePages](os/arch/src/arch/paging_ext.rs) 的模块 //! 说明职责边界；SAFETY 注释写明不变量由谁建立。
- CE-08: PASS — evidence: 表：test | mechanism | assertion | mutation | verdict：test_resume_accepts_consistent_range（续游标：next 从交接游标起、used=0x3000，resume 若存 base 即红）；test_alloc_fails_closed_on_corrupted_cursor（未对齐游标被拒且不前进，去掉一致性守卫即红）；in_memmap_range_rejects_overflowing_span（u64 端点溢出被拒，改裸加即红）；test_segment_iter_filesz_exceeds_memsz_is_err（Err(FileszExceedsMemsz)，删检查即红）；linker_scripts_satisfy_boot_alignment_constraints（三份 .ld 基址与 DRAM 范围，基址漂移即红）；test_boot_postconditions_reject_virtual_base_exactly_u32_max（边界严格，>= 笔误即红）。
- 回读: 必读清单全部 100% 读完（12 个 os .rs、6 个非 .rs 代码文件、设计/事实/正文三份材料），设计 66 行逐段对照代码。
- 结构判定: 五个位置全部给出 verdict；1 条 P2（§Ch2 陈旧方法名），其余四节 OK。
- 未读懂处: 无。
- TEST-DELTA: +0（代码冻结，本轮无测试改动）。
SUBTRACTION-TABLE（相对 C 的新增抽象，4 数据行）:
| 新增项 | 实现/调用点 | 封住的非法态/消除的重复 | 教学概念账 | verdict |
|---|---|---|---|---|
| HugePages::split_huge | x86_64/arm64/riscv64 与 MockPaging 四实现；arch/boot.rs 调用 | 大页拆分策略集中一处 | 大页机制 | PASS |
| PageSize | 构造只收 2 的幂且 ≥4 KiB；try_as_usize 可失败 | 字节数/页数/移位的裸整数混淆 | 页大小 | PASS |
| BootPageSupport | detect_boot_page_support → plan_boot_pages | 能力快照与映射决策分离 | 能力 vs 策略 | PASS |
| PlacementPool | place_modules（两个 self-boot face） | 三个相邻 u64 的角色互换 | 无新概念 | PASS |

SUBAGENT WORK END
