<!-- wf5 {"body_sha": "28f459bfd89538d9c0fead8ee0960a4a1c0b507178fe1f6854a77e0f4bb53ffc", "commit": "af0ba328d69a3a847e491b07c2f65fe956f80ce3", "dispatch": "ses_wf502higheoutline02instrua713a9c819a8", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch6/r02-b707ef33/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "outline-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P3] §6.2 — 第四组只给 `os/qemu-tests/run_qemu.sh x86_64 <test-efi>` 一条调用，却把三架构的 `FAIL:` 行一起列出（x86_64/aarch64 的 `PC outside the loaded kernel image`、riscv64 的 `PC not at high address (riscv64 delta path broken)`）；照抄这条命令只能看到 x86_64 的行，且 `qemu_int.log` 只在 x86_64 分支由 `-d int,cpu_reset -D /tmp/qemu_int.log` 产出。最小修法：写成 `run_qemu.sh <arch> <test-efi>`（或分别给三条调用），并注明 `qemu_int.log` 只有 x86_64 有。依据: §6.2
- [P3] §6.2 — 第五组给了 `$pc` 的等式，`$sp` 却只说「对照 `kern_stack_top`」：x86_64 的入口 SP 是 `kern_stack_top − 24`（`sp + 24 == kern_stack_top`），aarch64/riscv64 才是 `sp == kern_stack_top`，按字面对照会在 x86_64 上读错。最小修法：在第五组写出三架构各自的 `$sp` 预期。依据: code:§Ch4. 衔接声明

## Verdicts

- §02-higher-half-kernel — Ch6 大纲 OK — §02-higher-half-kernel — Ch6 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §02-higher-half-kernel — Ch6 大纲, §本质 / 大纲原则
- §构件声明 OK — §02-higher-half-kernel — Ch6 大纲, §本质 / 大纲原则
- §Ch6 大纲（诊断） OK — §02-higher-half-kernel — Ch6 大纲, §本质 / 大纲原则
- §6.2 RESOLVED — F-05e317d3871f — "x86_64/aarch64 另有 `PC outside the loaded kernel image`"
- §6.2 RESOLVED — F-75bcf4f5d845 — "生产镜像的 `nm` 值本身就是高半 VMA，不另加 `delta`"
- §6.1 RESOLVED — F-d5e4ef5137eb — "分诊表按「症状（含故障时刻）→ 怀疑对象 → 确认动作（指向 §6.2 命令组）」组织"
- §6.2 OPEN — F-ff9e740e4e54

## Probes

- 前置缺口: §6.1 的「§6.2 第几组」「L3b/L5」「L5/L9」：命令组号与 L 编号要到 §6.2 才展开，§6.1 已把它们当既有词汇使用（本章内 §6.1 → §6.2 前指）。
- 最强结构风险: §6.2 承载全部确认动作（§6.1 七行的确认动作都指向它），若任一命令组不可复算，§6.1 的对应行就悬空；仍成立的理由：两节紧邻，§6.1 逐行点名具体组号，§6.2 逐组给出命令与预期读数，按顺序执行即可回填。
- 未决点: F-ff9e740e4e54 的命令与期望值已补，但 0xF0400000/0x00400000 仍无名字与出处（它们是 C 侧 minix3 i386 kernel.lds 的 _kern_vir_base/_kern_phys_base，不是 os/kernel-image/*.ld 的常量），读者无法判断 961 与 0xf0000000 各自验证什么。
- 结构判定: 五字段齐全，依赖图只在 §6.1 → §6.2 一处前指，章末掌握物落在两节的「学会能」里。

SUBAGENT WORK END
