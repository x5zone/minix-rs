<!-- wf5 {"body_sha": "1f447abf293c95210436bd2b80a270cb952074dd3030feb734f693839023c053", "commit": "622406ce29817fc827876079b54c2dd3603d5b32", "dispatch": "ses_wf502highecode05design6681eeb4771e", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "os/qemu-tests/run_all.sh": 1.0, "prompt/briefs/design-review.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r05-af3d8da6/design-review.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r05-af3d8da6/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-review", "round": "r05", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- CE-01: PASS — evidence: 表：failures=[]，warnings=[CE-02, CE-05, CE-06, CE-08]（其中无 CE-01）；代码集 11 个 os/**/*.rs 由引擎预跑，无 std 泄漏报告
- CE-02: PASS — evidence: 表：PageSupportError | 无 errno（boot 能力事实错误，非 OS ABI）| 无 C 对位；ElfError | 无 errno（ELF 解析错误）| minix3/sys/lib/libsa/loadfile_elf32.c 的失败分支；代码集未自造 Minix 错误码
- CE-03: PASS — evidence: 表：failures=[]（CE-03 不在 warnings）；[HugePages](os/arch/src/arch/paging_ext.rs) 属 arch trait（硬件名豁免），通用层接口未见 CR3/PTE 编码
- CE-04: PASS — evidence: 表：Rc/RefCell 命中 0；BKL 区间 [idle](os/kernel/src/lib.rs) 在 halt 前 bkl_unlock、唤醒后 bkl_lock，[finish_and_restore](os/kernel/src/lib.rs) 在 restore 前释放；共享态用 AtomicU64/SyncUnsafeCell
- CE-05: PASS — evidence: 表：[HugePages](os/arch/src/arch/paging_ext.rs) | pg_utils.c 的 pg_identity/pg_mapkernel | 重设计 | 大页是能力，策略与机制分离 | 各架构直写大页分支（否决）| PASS | delta: 首轮无基线（M-1..M-10 同记）
- CE-06: FAIL — evidence: [scheduler_loop](os/kernel/src/lib.rs) 与 [finish_and_restore](os/kernel/src/lib.rs) 各留一段自述待删的过渡探针：「Discriminating probe (meant to be removed after use)」的 SF_N 只做计数不输出；「Do not remove yet」的 RFS 段里 ep/pdmv/root 计算后未使用
- CE-07: PASS — evidence: 表：关键共享项带五标签，[KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 有 @semantic/@c-anchor/@owner/@failure/@test，[run_self_boot](os/kernel-image/src/bootface_common.rs) 同；SAFETY 写明不变量来源，如 [table_magic_ok](os/kernel-image/src/bootface_common.rs) 引用 select_boot_table 的保证
- CE-08: PASS — evidence: 表：CE-08=REPORT、failures=[]；具名断言 [test_segment_iter_filesz_exceeds_memsz_is_err](os/libs/minix-elf/src/lib.rs)、[test_resume_rejects_cursor_past_end](os/kernel/src/boot_alloc.rs)；cargo test 由引擎机械层执行
- [P1] §02-design.v4 — CE-06 FAIL：os/kernel/src/lib.rs 的生产路径仍留两段自述待删的过渡探针（SF_N 只做计数不输出；RFS 段的 ep/pdmv/root 计算后未使用）— 删除两段探针；若证据仍需保留，把值真正输出并登记跟踪项 — 依据: §Ch2. 四条不变量, body-ch12:§2

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OPEN — 依据: §Ch2. 四条不变量, body-ch12:§2
- §Ch1. 核心抽象 OK — 依据: body-ch12:§1.1, fact:fact#F1
- §Ch2. 四条不变量 OK — 依据: body-ch12:§1.2, fact:fact#F1, fact:fact#F3
- §Ch3. 决策清单 OK — 依据: body-ch12:§2, fact:fact#F1
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, fact:fact#F3

## Probes
- 结构判定: 五位置全量复核；Ch1–Ch4 与代码集对齐，§02-design.v4 因 CE-06 的过渡探针记 OPEN。
- 回读: M-1..M-10 的「当前落点」逐个在代码里定位，全部命中，无一条指向不存在的符号。
- 未执行项: cargo test 与 code-excellence-check 本轮不重跑；CE 的机械结论直接引用引擎预跑表。

SUBAGENT WORK END
