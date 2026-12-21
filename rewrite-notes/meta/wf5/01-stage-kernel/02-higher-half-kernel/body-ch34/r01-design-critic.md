<!-- wf5 {"body_sha": "1ac3ef3fbd39f3976ba4fd62929f1734d128363f5fb961c32f804efaa3024a43", "commit": "fce5ba42c3ba59f82bdf40e81f3972fe7bef874a", "dispatch": "ses_wf502highebodych301design4295c248e6e8", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r01-a8a74c30/artifact/body-ch34-29bf813c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r01-a8a74c30/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "df744ef5ad3eed17d13eb2edfb86a4a16939ec2f1c3871287a61d73c6ad045a6"}} -->
## Findings

- [P1] §3.1 — 自引导常量的对账归属写错：L9 只读 `bootface_common.rs` 对跨距，两个基址由宿主测试 `bootface_bases_match_linker_scripts` 与 `.ld` 对账，且不存在“x86_64 读 `bootface.rs`”的分支（`bootface.rs` 只编 riscv64 面）。最小修法：改写括注为“跨距由 L9 读 bootface_common.rs 对账；基址由 bootface_bases_match_linker_scripts 对账（riscv64 读 bootface.rs、aarch64 读 bootface_a64.rs）”，删去 x86_64 读 bootface.rs 的说法。依据: §3.1, outline-ch34:§3.1
- [P0] §3.2 — `Elf64Ehdr` 摘录与偏移表把 `e_type`、`e_machine` 写成结构体字段；实际结构体只存 `e_entry/e_phoff/e_phentsize/e_phnum`，`e_type` 仅在 `parse_ehdr` 内做局部校验（偏移 16），`e_machine` 与 `machine_type` 已删除。最小修法：摘录删两行，偏移表把 e_type 改述为“局部校验、不入结构体”、删 e_machine 行，并在“丢了”清单补这两项。依据: §3.2, code:§Ch4. 衔接声明
- [P1] §3.2 — “`SegmentIter::new` 与 `parse_phdr` 的表范围算式仍是未检查加法（D2-01）”不成立：两处都用 `checked_mul`/`checked_add` 并以 `PhdrOutOfBounds` 拒绝，`SegmentIter::new` 还做整表边界检查。最小修法：删去这条“残留”断言，或改写为已核实的边界（表项偏移与表范围均为 checked）。依据: §3.2, outline-ch34:§3.2
- [P2] §3.2 — “`segment_spans` 还拒绝 `paddr + filesz`、`mem_end < file_end`”与代码不符：`file_end` 用 `wrapping_add`，`mem_end < file_end` 没有检查（注释说明二者不可达、有意不做）。最小修法：改为“`segment_spans` 以 checked 运算拒绝 `paddr + memsz` 与源区间溢出，并对 offset/filesz 做 `usize::try_from`”。依据: §3.2
- [P2] §3.2 — 摘录把 `Elf64Phdr` 写成 `pub struct` 且字段带 `pub`，实际是私有结构体（设计明说“`Elf64Phdr` 收为私有”）。最小修法：摘录改成 `struct Elf64Phdr` 并去掉字段的 `pub`。依据: §3.2, code:§Ch4. 衔接声明
- [P2] §3.3 — `const KERN_SIZE` 的锚点指向 `os/kernel-image/src/bootface.rs`，该常量实际定义在 `bootface_common.rs`（`pub(crate) const KERN_SIZE: u64 = 0x40_0000`），bootface.rs 里没有它。最小修法：锚点改为 `[const KERN_SIZE](os/kernel-image/src/bootface_common.rs:const KERN_SIZE)`。依据: §3.3, outline-ch34:§3.3
- [P0] §3.4 — 把 `split_huge` 列为 `Paging` 成员并称“24 个成员（`PAGE_SIZE` 与 23 个方法）”；实际 `Paging` 是 23 个成员（`PAGE_SIZE` + 22 个方法），`split_huge` 在 `HugePages`（带默认实现），设计明说“大页机制只放在 HugePages 一个 trait”。最小修法：从清单删去 `split_huge`，改为“23 个成员（const PAGE_SIZE 与 22 个方法）”。依据: §3.4, code:§Ch3. 决策清单, outline-ch34:§3.4
- [P2] §3.5 — 同 §3.3：`const KERN_SIZE` 锚点指向 `bootface.rs`，实际在 `bootface_common.rs`。最小修法：改锚点到 `bootface_common.rs`。依据: §3.5, outline-ch34:§3.5
- [P0] §3.7 — “三份实现另在本地断言 `stack_top & 0xF == 0`（x86_64 另查 `(stack_top − 24) ≡ 8 (mod 16)`）”不成立：三份实现都没有本地断言，只调 `kinfo.kern_stack_top()`；设计明说“x86 的恒真二次断言已删除”。最小修法：删该句与表中括号注，职责改为“栈顶对齐只由 boot_validate_and_prepare 预检、入口 SP 由 kmain_verify 检查”。依据: §3.7, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- [P1] §3.7 — 引用 `arch_boot_resume_high_half`，全树不存在该符号；aarch64 的壳就是 `resume_after_v1_decode`，它直接把两行 landmark 传给 `resume_additive`。最小修法：删去该名，改为“经 resume_after_v1_decode 的泛型体（aarch64 壳带两行路标）”。依据: §3.7, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- [P3] §3.7 — 表行映射写成“三条（第 1、2、4 行）”，但第 3 条“只调用一次”对应第 5 行，第 4 行只是 Safety 第 3 条里的对齐预检。最小修法：改为“第 1、2、5 行（第 4 行属第 3 条的对齐预检）”。依据: §3.7
- [P2] §4.2 — “或经 `Deref` 直接读字段”不成立：`KernelImage` 没有 `Deref` 实现，布局只能经 `layout()` 取出。最小修法：删去该括注。依据: §4.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- [P2] §4.3 — Step 1 摘录与正文把 `identity_piece_is_device` 写成三参数 `(addr, DEV_PIECE, device_windows)`，实际签名是 `(piece, windows)`，`DEV_PIECE` 是函数内使用的文件级常量。最小修法：两处改为 `identity_piece_is_device(addr, device_windows)`。依据: §4.3, outline-ch34:§4.3/4.4 建根与成对跳转
- [P2] §4.3 — “`jump_to_kmain` 三架构均再对齐一次”不成立：riscv64 实现没有对齐指令，只有 x86_64 的 `and rsp, -16` 与 aarch64 经 x2 的四条。最小修法：改为“x86_64/aarch64 对齐，riscv64 依赖 kern_stack_top 已对齐”。依据: §4.3, outline-ch34:§4.3/4.4 建根与成对跳转
- [P1] §4.4 — 摘录头“两条 16 字节对齐断言省略”不实：实现里没有断言可省。最小修法：删去该括注。依据: §4.4, code:§Ch4. 衔接声明
- [P1] §4.4 — “源码注释记录的读数是 `0xffffffc00000477a + 0xffffffbf7ffe0000 → 0xffffff7f7fe0477a`”不可核实：当前 `riscv64/higher_half.rs` 与全树 `*.rs` 都搜不到这些数。最小修法：删去“源码注释记录的读数”及随后的复算，或改成不署给源码的自算示例。依据: §4.4, outline-ch34:§4.3/4.4 建根与成对跳转
- [P2] §4.4 — 对照表“栈对齐 16 字节”一行的 riscv64 格写 `li t0,-16 / and sp,sp,t0`，实现里没有这两条。最小修法：改为“——（依赖 kern_stack_top 已对齐）”。依据: §4.4, outline-ch34:§4.3/4.4 建根与成对跳转
- [P1] §4.5 — “aarch64 的壳再转 `arch_boot_resume_high_half`，带两行路标”引用不存在的符号；壳是 `resume_after_v1_decode` 本身，两行 landmark 直接传给 `resume_additive`。最小修法：删去该名，改述为壳内直接调 `resume_additive`。依据: §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照
- [P2] §4.5 — “生产 `kmain` 用 `ptr::eq` 断言形参与 `KERNEL_INFO` 同址”不成立：kmain 用 `arg_addr == stored_addr || ±delta` 的别名断言（接受高半与物理视图两种别名），全树没有 `ptr::eq`。最小修法：改为“用地址别名断言（高半或物理视图）”。依据: §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照

## Verdicts

- §3 OK — 对照: §3. Rust 设计决策, outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.0 OK — 对照: outline-ch34:§本质 / 大纲原则, code:§Ch1. 核心抽象
- §3.1 OPEN — 依据: §3.1, outline-ch34:§3.1
- §3.2 OPEN — 依据: §3.2, code:§Ch4. 衔接声明
- §3.3 OPEN — 依据: §3.3, outline-ch34:§3.3
- §3.4 OPEN — 依据: §3.4, code:§Ch3. 决策清单, outline-ch34:§3.4
- §3.5 OPEN — 依据: §3.5, outline-ch34:§3.5
- §3.6 OK — 对照: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 OPEN — 依据: §3.7, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §3.8 OK — 对照: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §失败现场： OK — 对照: outline-ch34:§构件声明, fact:pre
- §4 OK — 对照: §4. 实现详解, outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — 对照: outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.1 OK — 对照: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1, code:§Ch4. 衔接声明
- §4.2 OPEN — 依据: §4.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.3 OPEN — 依据: §4.3, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.4 OPEN — 依据: §4.4, code:§Ch4. 衔接声明
- §4.5 OPEN — 依据: §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — 对照: outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F1, fact:fact#F3

## Probes

- 未读懂处: §4.5 的五条通路计数与“四种协议段/交接面”依赖 01 篇，本切片内无法核实。
- 可删句: §4.1 的“R4 之前……本轮……”历史叙述，以及 §4.4 中源码已不存在的读数复算。
- 回读: §3.2 的 Elf64Ehdr 摘录与 os/libs/minix-elf/src/lib.rs 的实际字段对不上，需要回读。
- 结构判定: Ch3 的失败对照内联在各节、Ch4 无失败对照，符合构件声明按章判的判据。

SUBAGENT WORK END
