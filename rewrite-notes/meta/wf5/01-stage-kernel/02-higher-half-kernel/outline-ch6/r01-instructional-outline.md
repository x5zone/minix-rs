<!-- wf5 {"body_sha": "61d9d0cd5c8346d4febc27688141e04ff9ff13ea3ad01002869e6e0a88b175de", "commit": "159d550e8abfb7df90e231e6cff8b0edd8f32f81", "dispatch": "ses_wf502higheoutline01instru45744d5172f7", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch6/r01-94ef22c6/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "outline-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P1] §6.1 — 分诊表只落到「症状、怀疑对象」两列，标题与「学会什么」承诺的确认命令、三个故障时刻都没有对应行，读 p_paddr 与栈回溯所需的 readelf/GDB 又到 §6.2 才讲，形成 §6.1 依赖 §6.2 的倒置。 — 最小修法：每行补「确认命令（指向 §6.2 第几组）加故障时刻标签」，或在 §6.1 开头先给最小命令块，并删掉没有内容支撑的时刻。 — 依据: §Ch6 大纲（诊断）, §6.2, code:§Ch2. 四条不变量
- [P2] §6.1 — 诊断注记与术语候选「临时打印」指向的实物不存在：`preA` 打印已不在源码，`0x1ddda2ee` 在上游 fact/design 也没有定义，读者无法验证或定位。 — 最小修法：删掉这两条读数与术语，或明确标为历史并指向解释它的章节，只保留现行的 `arch_boot entered`。 — 依据: §6.1, §构件声明
- [P2] §6.1 — 锚点集与「讲什么」不对应：跳转目标算式只有 riscv64 有，锚点却给 x86_64 与 riscv64 而漏 aarch64，栈顶派生与帧指针链又没有锚点。 — 最小修法：按行配锚点，补 `os/kernel/src/arch/aarch64/higher_half.rs:jump_to_kmain` 与 `os/libs/minix-boot/src/kernel_info.rs:derive_kern_stack_top`，或删掉无锚点的行。 — 依据: §6.1, code:§Ch2. 四条不变量
- [P1] §6.2 — 第四组的预期输出与现行 `kmain_verify` 不符：x86_64/aarch64 判 `pc_in_image` 并打 `FAIL: PC outside the loaded kernel image`，只有 riscv64 判高半并打 `FAIL: PC not at high address (riscv64 delta path broken)`，不存在给 x86_64/aarch64 的 `INFO: PC not at high address` 参考行。 — 最小修法：按现行三条分支改写预期，并标明各自只在失败时出现。 — 依据: §6.2, code:§Ch2. 四条不变量
- [P2] §6.2 — 第二组的「两条 `printf` 常量」不可复算：没有给命令、文件与预期值，三份 `.ld` 里也搜不到 `printf`。 — 最小修法：删掉这一句，或写出具体命令与两条常量的名字和期望值。 — 依据: §6.2, code:§Ch2. 四条不变量
- [P1] §6.2 — 第五组没有可复制的 GDB 命令，且 riscv64 的 `$pc = nm 值 + delta` 与源码注释方向相反：`kmain_VMA = kmain_runtime_low + delta`，断在 `kmain` 时两条腿都应是 `nm` 值，direct 腿跳转前才是 `nm` 值减 `delta`。 — 最小修法：给出完整 `gdb` 命令与两条腿各自的读数等式，或删掉 `delta` 等式，只留 `$pc`/`$sp` 对照 `kern_stack_top`。 — 依据: §6.2, §6.1
- [P3] §6.2 — 第三组说「L0–L10 的 `PASS`/`FAIL`」，但单架构 aarch64/riscv64 运行没有 L10，脚本只在 x86_64/all 下跑 C 段归属检查。 — 最小修法：写成「L0–L9，x86_64/all 另有 L10」，或说明四种调用的差别。 — 依据: §6.2
- [P3] §本质 / 大纲原则 — 三架构行把「L4 平移量与 GDB PC/SP 读数」记到 §6.1/§6.2 名下并说「见表」，但 §6.1 没有 L4/GDB 内容，大纲里也没有这张表。 — 最小修法：改成「§6.2 的表给出…」，或在 §6.1 教学要点里写明它只做症状归类。 — 依据: §本质 / 大纲原则, §6.1, §6.2

## Verdicts

- §02-higher-half-kernel — Ch6 大纲 OK — 对照 §本质 / 大纲原则, §构件声明, §Ch6 大纲（诊断）, §6.1, §6.2, code:§Ch2. 四条不变量，整体骨架成立、细节阻断在子位置
- §本质 / 大纲原则 OK — 对照 §6.1, §6.2, code:§Ch2. 四条不变量，本质段说清「不引入新机制、把前五章编成分诊表」，三架构行只有位置归属的 P3 偏差
- §构件声明 OK — 对照 §6.1, §6.2, code:§Ch3. 决策清单，四项形式齐全，失败对照=无 是模板对非 Ch3 章节的唯一允许值，术语「临时打印」的内容问题记在 §6.1
- §Ch6 大纲（诊断） OK — 对照 §6.1, §6.2, code:§Ch2. 四条不变量，两节先后顺序可读，具体缺口在子位置的 finding 里
- §6.1 OPEN — 依据: §Ch6 大纲（诊断）, §6.2, code:§Ch2. 四条不变量
- §6.2 OPEN — 依据: §Ch6 大纲（诊断）, code:§Ch2. 四条不变量

## Probes

- 前置缺口: §6.1 的三故障时刻（分页开启后立刻 / 恒等映射被移除时 / 首次切地址空间后）只写在「学会什么」，讲什么只按低半/高半二分。
- 最强结构风险: §6.1 到 §6.2 的依赖倒置（分诊表第三列后置）已作为 §6.1 的 P1 finding 记录；两节整体顺序仍有理由，分诊先决定要跑哪组命令，命令再回填第三列。
- 三架构判定: 三架构行存在并点明「语义同一、读数因架构而异」，但 L4/GDB 读数只落在 §6.2，§6.1 无对应内容。
- 可删句: §6.2 第二组的「两条 printf 常量」在三份 .ld 里没有对应，可删。
- 回读: §6.1 读完仍需回读 §6.2 才知道 p_paddr 与栈回溯怎么读。

SUBAGENT WORK END
