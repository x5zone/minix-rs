<!-- wf5 {"body_sha": "47162f2728458e584de58c39f4ecfd60951b8c23701f9e83a7d49305fc59c353", "commit": "d82c7e8be28d37823e063aba955f979f3f1d8c4c", "dispatch": "ses_wf502highebodych601beginn09839009b307", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r01-d9e393fd/artifact/body-ch6-8eb36685.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r01-d9e393fd/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch6": "1507ddc678490ced0bde12abd68d210ba3e9575e0e158caddea4940c3819040c"}} -->
## Findings
- [P0] §6.2 — 第二组的放宽对照写错：实际 `grep -c 'AT(' os/kernel-image/*.ld` 是 aarch64 5、riscv64 4、x86_64 4，正文两处都说「另两份各 5 条」。 — 把「x86_64 仍 4、另两份各 5」改成「aarch64 5、riscv64 与 x86_64 各 4（多出的一条来自 aarch64.ld 头注释）」，或删掉该对照只留 `: AT(` 的口径。 — 依据: outline-ch6:§6.2
- [P2] §6.2 — 第五组把 shell 命令与 GDB 会话混在同一围栏，`$` 前缀只在第五组出现，且 `qemu ... -s -S` 会占住终端，没说另开终端或后台运行；逐行照抄会卡住。 — 拆成「终端 A：QEMU（或加 &）」与「终端 B：GDB」，GDB 输入行统一注明是 GDB 提示符而不是 shell。 — 依据: outline-ch6:§6.2
- [P2] §6.2 — 第五组的数值按单一工件写死（`nm` 的 0x80200144、`break *0xffffffc000200144`），又同时给出生产镜像的 L4 平移量 0xffffffbf7fe00000 与测试载体的 delta 0xffffffbf80000000，没说两者相差 0x200000 的原因。 — 先 `nm <工件> | grep kmain` 取值再算 break 地址，把 0x80200144 标成示例；并注明测试载体把 DRAM_BASE 0x80000000 当 `kern_phys_base`、镜像实际链接在 0x80200000。 — 依据: outline-ch6:§6.2
- [P2] §6.2 — 关键行/失败行不是脚本原样输出：L4 例写成中文改写「（= 0xffff800000000000，违例 0 段）」（实际 `all PT_LOAD vaddr-paddr translations equal (0xffff800000000000, 0 violations)`），`CHECK-LAYOUT=PASS（x86_64）` 用全角括号（实际半角），第四组说失败项以 `FAIL:` 开头（实际 `  FAIL:` 带两个前导空格）。 — 关键行一律逐字引用，中文解释放引文外；全角括号改半角；`FAIL:` 写清前导空格或说明去空白后匹配。 — 依据: outline-ch6:§6.2
- [P2] §6.1 — 第 4 行的确认动作「在 kmain 入口打印 SP 与 kern_stack_top」没有说手段，也没指向 §6.2 第五组；大纲要求确认命令落到 §6.2 第四/五组的 SP 读数。 — 改成「用 §6.2 第五组的 GDB 读 `$sp`（x86_64 为 `$rsp`），与 `kern_stack_top` 的派生值比对」。 — 依据: outline-ch6:§6.1
- [P3] §6.0 — EBS 括注在本章没有对应症状（§6.1 表不出现 EBS），是读不到用处的定义。 — 删掉该括注，或在 §6.1 补一条 EBS 相关症状。 — 依据: §6.0
- [P3] §6.2 — 第一组注释「已在 R4 收进 .rodata」里的 R4 全文没有定义。 — 删掉「在 R4」，或改写成读者能懂的「已收进 .rodata」。 — 依据: §6.2
- [P3] §6.2 — 第四组括注「arm/riscv 看对应字段」暗示同样有 `qemu_int.log`，但 `run_qemu.sh` 只在 x86_64 分支加 `-d int,cpu_reset`。 — 把括注限定为 x86_64，或注明其他架构需自行加 `-d int`。 — 依据: §6.2
- [P3] §6.1 — 第 7 行「检查 higher_half.rs 的 asm 块」在仓库里有四个同名文件（三架构 + boot），未指明哪一个。 — 写成「各架构 `arch/<arch>/higher_half.rs`（三份）」。 — 依据: §6.1

## Verdicts
- §6 OK — outline-ch6:§本质 / 大纲原则, outline-ch6:§构件声明
- §6.0 OK — outline-ch6:§Ch6 大纲（诊断）, outline-ch6:§6.1, outline-ch6:§6.2
- §6.1 OPEN — 依据: outline-ch6:§6.1
- §6.2 OPEN — 依据: outline-ch6:§6.2
- §小结 OK — outline-ch6:§构件声明
- §术语 OK — outline-ch6:§构件声明

## Probes
- 未读懂处: §6.2 第五组：`$pc` 期望值一行覆盖 v1 send/receive、aarch64 direct-core、生产 riscv64 direct leg 与内联垫片四种通路，首读分不清手上的工件属于哪一种。
- 未读懂处: §6.2 第五组：生产 L4 平移量 0xffffffbf7fe00000 与测试载体 delta 0xffffffbf80000000 并列出现，差 0x200000 的原因要读源码才知道。
- 回读: §6.1 首行（三个故障时刻的嵌套括注）与 §6.2 第五组的 `$sp` 预期各读了两遍才对齐。
- 结构判定: §6.1 分诊表与 §6.2 五组命令按症状一一对应，结构成立；卡点集中在第五组的提示符混排与数值归属。

SUBAGENT WORK END
