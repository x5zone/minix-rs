<!-- wf5 {"body_sha": "8fe66b8d7eca1473df1e3dc0a9b4c5a2ec0883eb804eee8cb6c1422b9c5d9862", "commit": "622406ce29817fc827876079b54c2dd3603d5b32", "dispatch": "ses_wf502highecode05design47b435ae9b6e", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "os/qemu-tests/run_all.sh": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r05-af3d8da6/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r05-af3d8da6/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r05", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch3. 决策清单 — 设计里唯一的 [ARCH] 标记（Step 1 只铺实际恒等窗口、不继承 C 的低 4 GiB 全铺）没有进 M-1..M-10：Ch2 的标注段只给了标记与三处落点，决策表缺它的三档记录、C 源锚点、理由与否决备选，偏离台账不完整。 — 在 Ch3 增一行 M-11：档位 [ARCH]，C 源锚点 [`pg_identity`](minix3/minix/kernel/arch/i386/pg_utils.c)；理由写「32 位 C 在内核运行窗口内需要 4 GiB 全铺，64 位 Rust 不需要；未登记空洞保持 PRESENT 会掩盖野访问，最小窗口把它们变成页错误」；备选写「继承 C 的全铺恒等映射」并给出否决理由；Ch2 那段只留 [ARCH] 标记与三处落点。 — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- [P3] §Ch1. 核心抽象 — 四时刻表与 §Ch2 的 J1–J4 表重复同一组不变量（一个按时刻、一个按 ID 各说一遍），读者要自己把两张表对齐。 — 删 Ch1 的表，在 Ch2 表加一列「时刻」（链接/摆放/映射/进入）；四时刻与 J1–J4 的语义覆盖不变。 — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- [P3] §Ch2. 四条不变量 — `CheckedWindows` 这一族（单字段 `&[PhysRange]` token、`BootWindows::check` 唯一构造器、`as_slice` 访问器）只为保证「先校验后建表」；把校验挪进建表函数首句后，token 类型可以整个删掉。族级终态：token 删除，`check` 改为返回 `()` 并在 `build_bootstrap_root_and_enable` 内调用，`as_slice` 保留。 — 删 `CheckedWindows`；`build_bootstrap_root_and_enable` 改收 `&BootWindows` 与 `phys_addr_limit: u64`，首句 `windows.check(phys_addr_limit)`；三个调用点（`prepare_kernel_image_v1`、`arch_boot_impl`、`build_bootstrap_root_mock`）传 `support.phys_addr_limit()`。同一断言照跑，「未经校验就建表」不可表达的性质不减反强。 — 依据: §Ch2. 四条不变量
- 删法: §Ch1. 核心抽象 与 §Ch2. 四条不变量 — 删 Ch1 四时刻表，把「时刻」列并入 Ch2 的 J1–J4 表；同一组不变量只讲一遍，四时刻与 J1–J4 的语义覆盖不变。核对范围：本单元 11 个 os/**/*.rs 代码集、三份 .ld 与 check-layout.sh，调用点按全仓 rg 统计。

## Verdicts
- §02-design.v4 OK — 对照: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 对照: body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照: fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OPEN — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch4. 衔接声明 OK — 对照: §Ch4. 衔接声明, body-ch12:§1.3, body-ch12:§2.3

## Probes
- CE-01: PASS — evidence: 表：failures=[]；CE-01 不在 warnings（warnings=CE-02,CE-05,CE-06,CE-08）；freeze_failures=[]；代码集 11 个 os/**/*.rs
- 族级终态: CheckedWindows 族 = {单字段 token CheckedWindows, BootWindows::check 唯一构造器, as_slice 访问器}；三个调用点全在 os/kernel/src/lib.rs（prepare_kernel_image_v1、arch_boot_impl、build_bootstrap_root_mock）；终态是删 token、check 返回 () 并在建表函数内调用，as_slice 保留。
- 减法棘轮: 被审设计未附 SUBTRACTION-TABLE；本单元代码集的 HugePages（4 个实现）与 HigherHalf（三架构 + mock）都是既有 trait，不是单实现单导入者，本轮没有新增 trait/newtype 需登记；无占位行。
- 范围疑问: os/arch/src/lib.rs 的 x86_64/aarch64 `kernel_identity_mmio_regions` 只剩测试读者（os/kernel/src/vm_handoff.rs:1242），device_window 模块注释称其已被取代；不在本篇认领符号内，未写成 finding。
- 回读: 无；五份位置与全部必读文件都读完，没有读不下去的段落。

SUBAGENT WORK END
