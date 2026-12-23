<!-- wf5 {"body_sha": "a7c893fdc1a6d88221035f6309807f6f9d840d9abc0c99fc7d0b37ee7e10fd5e", "commit": "50daf4eee06ab565da662465c7e3369bf290a29b", "dispatch": "ses_wf502highebodych501editora04d6b545031", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r01-ef2bf904/artifact/body-ch5-4ffb92e9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r01-ef2bf904/editor.prompt.md": 1.0}, "role": "editor", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P0] §5.1 — 测试清单与源码不符：`grep -c '    fn test_' os/libs/minix-elf/src/lib.rs` 实际输出 23 而非 27，列出的 `test_machine_type`、`test_segment_iter_rejects_filesz_greater_than_memsz` 与四个装载仿真测试（`test_kernel_load_simulation_*`、`test_segment_copy_and_bss_fill`）都不存在；`grep -c '#\[test\]' os/boot-shim/src/loader.rs` 实际输出 47 而非 32，`test_load_segments_into_phys_memory_rejects_overlapping_elf` 不存在（真名 `test_overlapping_elf_is_rejected_by_validate`），`load_segments_into_buffer_*` 实为四条；§5.4 M6/M7 沿用同一读数。 — 按当前源码重算两处计数并逐名核对，删去不存在的装载仿真族，同步 M6/M7。 — 依据: code:§Ch3. 决策清单
- [P2] §5.1 — 第 37 行是 1057 字符的单段，把 28 个测试名连成一句，读者无法定位代表项。 — 拆成按对象分组的短列表（每组 3–5 条，其余指向表格或测试模块），只留代表项。 — 依据: outline-ch5:§5.1
- [P0] §5.2 — L9 的来源写错：`check-layout.sh` 的 L9 统一读 `src/bootface_common.rs` 的 `KERN_SIZE`（三架构同判），不存在按架构读 `bootface.rs`/`bootface_a64.rs` 的分工，§5.4 M10 也重复了同一说法；此外脚本头部注释逐条列到 L10，不是 L0–L8。 — L9 行改为「ELF 实测跨距 = `bootface_common::KERN_SIZE`（三架构同判）」，删去按架构文件归属的括注，M10 同步，并把 L0–L8 改为 L0–L10。 — 依据: code:§Ch4. 衔接声明
- [P2] §5.2 — L5 段一句里套了三层括注（472 字符），却漏掉大纲要求的失败链：链接期 ASSERT 先红，L9 还需区分「跨距大于 KERN_SIZE」与「小于且对齐」两种情形。 — 拆成两段：先写 ASSERT → L5 → `NoKernelPageSize` 的失败链，再单段解释 VMA 跨距与 LMA 跨距当前为何相等；补 L9 两种情形。 — 依据: outline-ch5:§5.2
- [P0] §5.3 — 「源码注释记录了实机读数（`0xffffffc0…`，修正前是 `0x8020…`）」并不成立：riscv64 载体的 `main.rs` 注释写的是「PC remains at a low address because QEMU -kernel loads the test binary at 0x8020_0000」，`higher_half.rs` 也没有读数记录。 — 删去这句读数来源，或换成真实可核的串口日志/测试输出并给出处；不要保留「修正前」的修复史。 — 依据: outline-ch5:§5.3
- [P2] §5.3 — 五项判据一段 534 字符、PC 判据一段 848 字符，读者要回读才能对上每条契约。 — 每条判据一行（判据、架构表达式、对应契约、失败串），载体参数另放小表。 — 依据: outline-ch5:§5.3
- [P0] §5.4 M12 — 覆盖状态写成「已覆盖（一次性手工，非常驻）」并称「不是常驻 CI 断言」，但仓库的 `kernel-tests.yml` 有 `kernel-layout-assertions` 作业在 kernel-image 变更时执行 `check-layout.sh all`，设计 Ch4 也以该 CI 作业为口径。 — 改为「已覆盖（CI 作业 kernel-layout-assertions）」，删去「一次性手工/非常驻」。 — 依据: code:§Ch4. 衔接声明, outline-ch5:§5.2
- [P0] §5.4 M13 — 证据写错：三份 `jump_to_kmain` 在生产路径上没有断言栈顶 16 字节对齐，x86_64 也没有 `(stack_top − 24) ≡ 8 (mod 16)` 的断言；对齐预检在 `boot_validate_and_prepare`（`kern_stack_top must be 16-byte aligned`），三份 jump 只有 asm，−24 只出现在注释里。 — 按设计 Ch3 改写 M13 证据：对齐由 `boot_validate_and_prepare` 预检，入口值由 QEMU `kmain_verify` 复核。 — 依据: code:§Ch3. 决策清单
- [P2] §5.4 — 多处过程痕迹与作者指令：「本轮复跑全 PASS」「NK4-A 的寄存器覆写修复与注释」「下一次新增机制时继续按同一格式补行」。 — 改为读者面向的事实陈述（如「check-layout.sh 三架构全 PASS」），删掉内部编号、修复史与写作指令。 — 依据: §5. 测试
- [P2] §5.4 — 大纲要求登记的四项不可证项没有出现：32 位 `PageSize::None` 宿主不可达、坏 FDT 由 QEMU 先拒、Mock 只验签名、`-> !` 时序不可观察。 — 在 §5.4 末段补一行不可证项清单（或并入 M 表的边界列），并说明各自缺什么证据。 — 依据: outline-ch5:§5.4

## Verdicts
- §5 OK — §5. 测试
- §5.0 OK — code:§Ch2. 四条不变量
- §5.1 OPEN — 依据: code:§Ch3. 决策清单
- §5.2 OPEN — 依据: code:§Ch4. 衔接声明, outline-ch5:§5.2
- §5.3 OPEN — 依据: outline-ch5:§5.3
- §5.4 OPEN — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明, outline-ch5:§5.4

## Probes
- 可删句: §5.1 末段「而真机测试的现场只有串口日志，定位要重新走一遍宿主就能做完的排查」可压成「真机只能靠串口日志定位」。
- 结构判定: Ch5 证据边界章：§5.0 导读、§5.1–§5.3 三层证据、§5.4 反转核对与小结/术语齐全；行内反事实是教学点，不是独立的失败对照构件。
- 回读: §5.2 的 L5 括注与 §5.3 的 PC 段各需回读一次，原因已写进对应 finding。

SUBAGENT WORK END
