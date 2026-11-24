DOC: 01-boot-shim-bootstrap.md
CHAPTER: 6
VERDICT: DEFICIENT

IDENTITY AND ANCHOR CHECK
- Summary 第 3 行 records INPUT-SHA256 `2a3a6fd1f29830d4639d0043ce5f6464648ed181d6c244a0f826497b5d85c7d2`; `sha256sum` of the slice returns the same value. The summary was built from this slice, so the defects below are content defects rather than a stale-input mismatch.
- Most line anchors are accurate: spot checks at slice 第 7 行, 第 19 行, 第 29 行, 第 45–47 行, 第 58 行, 第 60 行, 第 82 行, 第 109 行, 第 129 行, 第 168 行, 第 187–191 行 and 第 195–201 行 all match the cited content. The verdict rests on the items below, not on wholesale line drift.

WRONG ITEMS
1. Summary 第 6 行 says `第 5 章 第 5 章 五个真机门脚本与 第 5 章 已知诊断边界`. Slice 第 15 行 says `第 5 章 §5.4 的五个真机门脚本与 §5.5 的已知诊断边界`. The duplicated `第 5 章` and the loss of the two subsection anchors are not in the slice.
2. Summary 第 38 行 says `列出只为对照第 2 章的断言行为`. Slice 第 90 行 says `列出只为对照 §2.1/§2.2 的断言行为`. Two subsection anchors are collapsed into one chapter reference.
3. Summary 第 61 行 says `五条生产腿见第 3 章 第 3 章`. Slice 第 199 行 says `五条生产腿见第 3 章 §3.6`. The duplicated chapter reference and the loss of `§3.6` are not in the slice.
4. Summary 第 51 行 adds `SKIP 不是门通过` and `本节未给脚本退出码语义 … 下游不要用“脚本跑完/退出状态正常”代替关键行判读`. Slice 第 129 行 only says the U-Boot script prints the SKIP reason and U-Boot version on a host-compatibility gap and that one should troubleshoot by each script's actual output. The added pass/fail rule and exit-code caution are not slice content; if retained, they must be labelled as downstream inference.
5. Smaller anchor losses: summary 第 29 行 omits the slice 第 66 行 pointer `见 §5.5 的已知诊断边界`; summary 第 34 行 omits the slice 第 82 行 pointer to §3.2's `两个 .bss` argument; summary 第 57 行 omits the slice 第 183 行 pointer `§5.4 的判据列`.

MISSING MATERIAL
6. Three failure-mode rows are absent even though summary 第 44 行 says `其余行同样一信号一动作` and names only the snapshot row (slice 第 103 行) and the page-switch row (slice 第 105 行):
   - Slice 第 102 行: boot-shim image loaded above 4 GiB; the boot identity window assertion `end <= BOOT_IDENTITY_MAP_END` fails closed with a readable message.
   - Slice 第 106 行: firmware without WRITE_BACK classifies the kernel span as Side; `validate_requiring_sources` fails closed with `declared RAM authority … has no source records`; the next step is to inspect `conv/res` and the WB bit.
   - Slice 第 107 行: `KernelInfo` slice reads back all zero; the VM side panics with `no free memory regions`; the next step is to check whether `store_kernel_info` stored all six blocks.
7. The bare-QEMU command block at slice 第 131–143 行 (OVMF/AAVMF pflash setup, VARS copy, x86_64/aarch64/riscv64 invocations) is not represented at all. Section 6.4 is presented as `可复制命令`, so this is a material gap for downstream use.
8. Summary 第 46 行 says only `其余三腿本就没有这条消息`. Slice 第 109 行 adds that those three legs have separate protections: the U-Boot shim computes an LMA span from ELF program headers and asserts it against the link upper bound and the bump pool; the two direct-core faces check the `place_modules` source range against the bump pool; the kernel removes the live bootstrap span via `vm_handoff::classify` and `for_each_live_bootstrap`. Without this, a reader can take `没有这条消息` to mean `没有保护`.
9. Slice 第 56 行's diagnostic trap is missing: seeing `v4` does not mean seeing `step0`, and not seeing `step0` does not mean validation was skipped; the reader must first check whether the leg belongs to the `仅直核面` column. Summary 第 18 行 gives the leg labels but not this reading rule.
10. Slice 第 157 行 says the riscv direct-core GDB session should use `break minix_kernel::arch_boot`; summary 第 54 行 stops at `arch_boot_resume_high_half` being aarch64-only, so the riscv direct-core recipe is incomplete.
11. Smaller omissions: slice 第 54 行's `  param_buf bytes=… first=…` direct-core readout (two leading spaces, no `boot-shim:` prefix) is absent; slice 第 51 行's step2c applicability is `仅 aarch64（直核与 v1 发送侧）`, while summary 第 19 行 drops `直核与 v1 发送侧`.

MINIMAL SUMMARY FIX (chapter unchanged)
- Restore the three cross-references exactly: summary 第 6 行 becomes `第 5 章 §5.4 的五个真机门脚本与 §5.5 的已知诊断边界`; summary 第 38 行 becomes `§2.1/§2.2 的断言行为`; summary 第 61 行 becomes `第 3 章 §3.6`.
- Replace summary 第 51 行's added sentence with the slice 第 129 行 content, or mark it `下游推断`.
- Add one compact bullet for the three rows at slice 第 102/106/107 行 with their signals and next steps.
- Add one compact bullet for the bare-QEMU block at slice 第 131–143 行.
- Append the three alternative-protection mechanisms from slice 第 109 行 to summary 第 46 行.
- Add the slice 第 56 行 v4/step0 trap and the slice 第 157 行 riscv direct-core GDB note.
- Optionally add slice 第 54 行 and the step2c leg detail.

REPLAY
- `sha256sum /home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch6-5fc84ca3.md` -> `2a3a6fd1f29830d4639d0043ce5f6464648ed181d6c244a0f826497b5d85c7d2  /home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch6-5fc84ca3.md`
- `grep -n '第 5 章 §5.4\|第 3 章 §3.6\|§2.1/§2.2' /home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch6-5fc84ca3.md` -> `15:- 第 5 章 §5.4 的五个真机门脚本与 §5.5 的已知诊断边界。`; `90:表的前两行是 **C 原作的失败模式** … 列出只为对照 §2.1/§2.2 的断言行为 …`; `199:- **生产腿**：当前源码里接线的完整启动路径；五条生产腿见第 3 章 §3.6。`
- `grep -n '4 GiB 之上\|WRITE_BACK\|读回全零\|SKIP 原因\|退出码' /home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch6-5fc84ca3.md` -> `102:| boot-shim 自身镜像被装载在 4 GiB 之上 …`; `106:| 固件不设 WRITE_BACK，内核跨度被分类成 Side …`; `107:| KernelInfo 切片读回全零 …`; `129:# 若关键行缺失 … U-Boot 脚本在宿主兼容缺口时打印 SKIP 原因与 U-Boot 版本 …`; no `退出码` match.
- `grep -n '裸 QEMU\|v4` 不等于看到 `step0\|riscv 直核会话改\|param_buf bytes=… first=' /home/xzhao/github/minix-rs/tmp/review-loop/01-stage/chapters/01-boot-shim-bootstrap/ch6-5fc84ca3.md` -> `54:|   param_buf bytes=… first=… …`; `56:**阶段标签对照** … 因此日志里看到 v4 不等于看到 step0 …`; `131:# 裸 QEMU（需要自己准备固件与磁盘时）…`; `157:(gdb) break minix_kernel::arch_boot_resume_high_half … riscv 直核会话改 break minix_kernel::arch_boot …`
