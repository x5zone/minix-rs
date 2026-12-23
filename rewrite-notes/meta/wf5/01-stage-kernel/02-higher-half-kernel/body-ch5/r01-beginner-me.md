<!-- wf5 {"body_sha": "a29adc56eff5b70b015ac15cf4ec33ec774f571cc1fce80c8a8a2ebbe5937dbe", "commit": "50daf4eee06ab565da662465c7e3369bf290a29b", "dispatch": "ses_wf502highebodych501beginn7e5950a2a735", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r01-ef2bf904/artifact/body-ch5-4ffb92e9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r01-ef2bf904/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P0] §5.1 — 测试清单与源码不符：minix-elf 实有 23 个测试、`loader.rs` 实有 47 个 `#[test]`（文档分别写 27 与 32），且 `test_machine_type`、`test_segment_iter_rejects_filesz_greater_than_memsz`、装载仿真族四个测试与 `test_load_segments_into_phys_memory_rejects_overlapping_elf` 在源码里都不存在（§5.4 的 M6/M7 也重复了错误数字）。最小修法：按当前源码重算计数，逐个核对清单里的测试名，删掉不存在项，并把实际存在的 `test_segment_iter_filesz_exceeds_memsz_is_err`、`test_overlapping_elf_is_rejected_by_validate` 留在表里。依据: §5. 测试, outline-ch5:§5.1
- [P3] §5.1 — 表格分了四族，下一段却说「这些测试覆盖三类对象」，而该段实际列了四条以上的调用路径。最小修法：把「三类对象」改成「若干对象」或按实际数目写。依据: §5. 测试
- [P0] §5.2 — L9 行说 x86_64/riscv64 读 `bootface.rs`、aarch64 读 `bootface_a64.rs`，但 `check-layout.sh` 的 L9 对三架构都读 `src/bootface_common.rs` 的 `KERN_SIZE`（§5.4 的 M10 行同错）。最小修法：改成「读 `bootface_common.rs` 的 `KERN_SIZE`」。依据: §5. 测试, outline-ch5:§5.2
- [P2] §5.2 — 「去掉 L5」一段是一个多层嵌套括号的长句，VMA 跨距与 LMA 跨度的区别埋在括号里，初学者要回读才能分开两个概念。最小修法：拆成三句（未对齐的后果；L5 查 VMA 跨距、阶梯查 LMA 跨度；将来段间只改 VMA 的填充出现时怎样维护）。依据: §5. 测试
- [P0] §5.3 — 「源码注释记录了实机读数（`0xffffffc0…`，修正前是 `0x8020…`）」在 `higher_half.rs` 里没有对应注释：`0xffffffc0…` 只是映射说明里的高半基址，`0x8020…` 是 QEMU 装载地址，不是「修正前」的 PC 读数，而且「修正前」属于迭代叙事。最小修法：删掉括号里的读数与「修正前」，改成「PC 落在 `kmain` 的高半 VMA（`delta` 补偿见 `higher_half.rs` 的说明段）」。依据: §5. 测试, outline-ch5:§5.3
- [P0] §5.4 — M12 说 L0–L10 是「一次性手工，非常驻」并写「本轮复跑」，但 `check-layout.sh` 由 CI 的 `kernel-layout-assertions` 作业在每次镜像改动时执行（`.github/workflows/kernel-tests.yml`），只是本地 `run_all.sh` 不调用。最小修法：改成「由 CI 的 `kernel-layout-assertions` 作业执行（本地 `run_all.sh` 不调用）」，删掉「本轮复跑」。依据: §5. 测试, outline-ch5:§5.4
- [P0] §5.4 — M13 说「三份 `jump_to_kmain` 在生产路径上断言 `kern_stack_top` 16 字节对齐，x86_64 另断言 `(stack_top − 24) ≡ 8 (mod 16)`」，但三份 `jump_to_kmain` 都没有断言（x86_64 是 `and rsp, -16` 后 `push 0`/`sub rsp, 8`）；真正的 16 字节对齐断言在 `arch_boot` 里（`os/kernel/src/lib.rs` 的 `assert!(kern_stack_top.0.is_multiple_of(16))`），入口 SP 由载体侧 `kmain_verify` 复核。最小修法：把证据改为「`arch_boot` 的栈顶对齐断言 + 载体侧 `kmain_verify`」。依据: §5. 测试, outline-ch5:§5.4
- [P2] §5.4 — M11 的「NK4-A 的寄存器覆写修复与注释」把评审编号与修复史写进正文，读者不知道 NK4-A 指什么。最小修法：删掉编号与「修复」，只写「行为性交接约定，无自动断言；注释记录了寄存器约定」。依据: §5. 测试
- [P2] §5.4 — M9 的「真机门只证明启动链走到调度器」与 §5.3 的「最后停在 `kmain`」矛盾（`test-higher-half` 在 `kmain_verify` 的停机循环里结束），读者无法判断「真机门」指哪一个测试。最小修法：点名具体的门，或改成「真机门只证明载体走到 `kmain`，不区分入口路径」。依据: §5. 测试

## Verdicts
- §5 OK — §5. 测试
- §5.0 OK — §5. 测试, outline-ch5:§Ch5 大纲（测试）
- §5.1 OPEN — §5. 测试, outline-ch5:§5.1
- §5.2 OPEN — §5. 测试, outline-ch5:§5.2
- §5.3 OPEN — §5. 测试, outline-ch5:§5.3
- §5.4 OPEN — §5. 测试, outline-ch5:§5.4

## Probes
- 未读懂处: §5.3 的「0xffffffc0…，修正前是 0x8020…」在源码里找不到出处，不知道这两个读数是哪来的。
- 未读懂处: §5.2 L9 行把 KERN_SIZE 的读取说成按架构选 bootface.rs/bootface_a64.rs，脚本实际读 bootface_common.rs，不知道信哪个。
- 可删句: §5.4 M12 的「本轮复跑全 PASS」和 M11 的「NK4-A」对读者没有信息。
- 回读: §5.2「去掉 L5」一段读了两次才把 VMA 跨距与 LMA 跨度分开。
- 结构判定: 三层证据的主线清楚，但 §5.1 的测试清单与 §5.4 的覆盖表最吃力，因为名字多、锚点少。

SUBAGENT WORK END
