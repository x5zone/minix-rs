<!-- wf5 {"body_sha": "ef330c19042367151b8ff2fa723dfd8dda33aa5110fbf4111d4ca80375104fd1", "commit": "50daf4eee06ab565da662465c7e3369bf290a29b", "dispatch": "ses_wf502highebodych501ch5te98e2c840a0f0", "reads": {"prompt/briefs/ch5-test-claims.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r01-ef2bf904/artifact/body-ch5-4ffb92e9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r01-ef2bf904/ch5-test-claims.prompt.md": 1.0}, "role": "ch5-test-claims", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P0] §5.1 — minix-elf 写「27 个测试」并列出 `test_machine_type`、`test_segment_iter_rejects_filesz_greater_than_memsz` 与四个 `test_kernel_load_simulation_*`/`test_segment_copy_and_bss_fill`；源码实算 23 个（文档自带的 `grep -c '    fn test_'` 命令即输出 23），且设计明说 minix-elf 只覆盖解析与段枚举、不镜像消费者拷贝/BSS 逻辑。 — 27 改 23，删去六个不存在的名字，把「装载仿真」族与「砍掉仿真族」反事实段改挂到 boot-shim 的 `test_bss_region_is_zeroed_after_load`/`load_segments_into_buffer_*` 上（§5.4 的 M6 同步）。 — 依据: §5.1
- [P0] §5.1 — `loader.rs` 写「32 个测试（grep 输出 32）」，文档自带命令实测 47；`test_load_segments_into_phys_memory_rejects_overlapping_elf` 不存在（重叠拒绝由 `test_overlapping_elf_is_rejected_by_validate`/`test_validate_rejects_overlapping_mid_segment_before_load` 覆盖），「三条 `load_segments_into_buffer_*`」实为四条。 — 32 改 47，换用真实测试名，并用当前源码复算同段的总数 136 与相关数 28（§5.4 的 M7 同步）。 — 依据: §5.1
- [P1] §5.4 — M12 说 `check-layout.sh` 是「一次性手工，非常驻」，与 `.github/workflows/kernel-tests.yml` 的 `kernel-layout-assertions` 作业（每次 kernel-image 变更执行 `check-layout.sh all`）及大纲的门链边界矛盾；「本轮复跑」还是过程痕迹。 — 改为「由 CI 的 `kernel-layout-assertions` 作业执行，本地 `run_all.sh` 不调用」，覆盖状态记为常驻 CI。 — 依据: §5.4, outline-ch5:§5.4
- [P1] §5.4 — M13 说「三份 `jump_to_kmain` 在生产路径上断言 `kern_stack_top` 16 字节对齐、x86_64 另断言 `(stack_top − 24) ≡ 8`」；实际断言只有 `boot_validate_and_prepare` 的一处（宿主负例 `test_boot_rejects_unaligned_kern_stack_top`），三个 `jump_to_kmain` 里是 asm 的 `and rsp,-16`/`push`/`sub`，没有 `(stack_top − 24)` 的断言。 — 证据改为「`boot_validate_and_prepare` 预检 + 宿主负例；x86_64 asm 序列保证入口 `RSP ≡ 8 (mod 16)`；`kmain_verify` 在载体侧复核 `sp_aligned`/`sp_exact`」。 — 依据: §5.4, outline-ch5:§5.4
- [P1] §5.4 — 大纲要求写明不可证项（32 位 `PageSize::None` 宿主不可达、坏 FDT 由 QEMU 先拒、Mock 只验签名、`-> !` 时序不可观察）与 C/Rust 常量无跨语言断言（`kernel.lds` 的 `_kern_size` 对 `bootface_common::KERN_SIZE` 只能人工同步），正文一条都没有，结论「都有对应证据或明确的证据边界」因此过度。 — 在 M 表后补一行清单，逐条写明四项不可证与人工同步边界。 — 依据: §5.4, outline-ch5:§5.4
- [P2] §5.2 — L9 行说 x86_64/riscv64 读 `bootface.rs`、aarch64 读 `bootface_a64.rs`；`check-layout.sh` 的 L9 只读 `bootface_common.rs` 的共享 `KERN_SIZE`（按架构选面的是 gates 的 `bootface_layout_constants_are_pinned`）。 — 改为「三架构同读 `bootface_common.rs` 的 `KERN_SIZE`；各面常量由 `bootface_layout_constants_are_pinned` 钉住」（§5.4 的 M10 同句）。 — 依据: §5.2, outline-ch5:§5.2
- [P2] §5.3 — 「源码注释记录了实机读数（`0xffffffc0…`，修正前是 `0x8020…`）」在当前源码里找不到：`higher_half.rs` 只解释两条路径的 delta，riscv64 载体注释反而写 PC stays low。 — 删掉这个括注，或改成引用 §4.4 的推导（PC 高半由 delta 路径决定，`kmain_verify` 的 `pc_at_high` 是判据）。 — 依据: §5.3, outline-ch5:§5.3
- [P3] §5.2 — 「脚本头部注释逐条列出 L0–L8」不实：头部列出的是 L0–L10（L9、L10 都在）。 — 改为「头部注释逐条列出 L0–L10」。 — 依据: §5.2
- [P3] §5.4（小结） — 「J3 只有代码审查与链尾证据」与 §5.0 的 J3 行及失败现场「J3 的映射步骤有宿主断言」自相矛盾。 — 改为「J3 的映射步骤有宿主断言，进入次序只有代码审查与链尾证据」。 — 依据: §5.4, §5.0

## Verdicts
- §5 OK — 对照 §5、§5.0：章首段的三层证据分工与 J 表、正文一致。
- §5.0 OK — 对照 §5.0、outline-ch5:§02-higher-half-kernel：J1–J4 的机制与证据指向和 §5.1–§5.4、源码一致。
- §5.1 OPEN — 依据: §5.1
- §5.2 OPEN — 依据: §5.2, outline-ch5:§5.2
- §5.3 OPEN — 依据: §5.3, outline-ch5:§5.3
- §5.4 OPEN — 依据: §5.4, outline-ch5:§5.4

## Probes
- 必读覆盖: 8 份必读文件均从头到尾读完。
- 机制表核对: M1–M13 逐行对照源码，M6/M7/M10/M12/M13 的证据行与源码不符。
- 计数复算: minix-elf 23（文档写 27）、loader.rs 47（文档写 32）。
- 未读懂处: 无。
- 可删句: §5.1 的「砍掉装载仿真族」反事实段（所依赖的四个测试不存在）。

SUBAGENT WORK END
