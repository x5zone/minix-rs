<!-- wf5 {"body_sha": "b8eeaa7072254601c1d330a44ac373f7740d803af380aa6872ebf2c6ee3ec711", "commit": "55f8d2359786d3a3b33986e5fa1ea0e72d7555d6", "dispatch": "ses_wf502higheoutline01reader4f0cadcea358", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r01-9407978d/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r01", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P0] §Ch2 大纲（C 源码分析） — 主线 ML-2 的装载侧没有对应节：事实 F4 的 PT_LOAD、p_vaddr/p_paddr 与镜像尾/栈（kernel.lds 的 _kern_size/_end、head.S 的 k_initial_stktop）在大纲里无落点，术语候选里的 PT_LOAD、p_vaddr/p_paddr 也无处使用。 — 在 §2.1 之后补一节「ELF 程序头与段装载」（锚 loadfile_elf32.c 的 loadfile 与 internalize_phdr），并在该节或 §2.1 给镜像尾与栈一个落点。 — 依据: scope:scope#本篇主线, fact:fact#F4, fact:fact#F1
- [P1] §2.3 — 本节要「重建进入高半的控制流」，但代码锚点只有 pre_init.c:pre_init：讲什么漏了开启分页的 vm_enable_paging，而「换栈跳 kmain」在 head.S 的 multiboot_init 末段，不在 pre_init.c，锚点撑不起学会什么（H2）。 — 补一个 head.S:multiboot_init 锚点，并把 vm_enable_paging 写进讲什么。 — 依据: fact:fact#F3, §2.2
- [P1] §1.0 — 「J1–J4」在全大纲没有任何定义或指路，读者与写正文的人不知道这四个不变量是什么（H1：核心概念没有可检查问法/边界）。 — 在 §1.0 用一句话定义 J1–J4，或删掉标签、直接写成四个问题。 — 依据: §1.0, §1.1
- [P1] §本质 / 大纲原则 — 「三架构的布局与进入机制各异」在 Ch1/Ch2 语境里等于宣称 riscv64 也有真实的布局与进入机制；Minix3 C 源没有 riscv64 实现，提及时必须明确标「示意」。 — 改为「x86-32 与 ARM32 两条真实路径的布局与进入机制各异；riscv64 只作示意」。 — 依据: §本质 / 大纲原则, §2.7
- [P2] §2.7 — 节号从 §2.3 直接跳到 §2.7，§2.4–§2.6 没有任何交代，读者会以为漏节。 — 改为 §2.4，或在 §2.7 开头一行说明 §2.4–§2.6 在哪里。 — 依据: §2.7
- [P2] §2.7 — 总结行把 riscv64 示意路径挂在 §2.7 名下，但 §2.7 的讲什么与学会什么只有 ARM32 入口与 x86-32 的同构差异，没有任何一节承诺讲 riscv64 示意。 — 在 §2.7 的讲什么里加一句「riscv64 只用于说明契约如何适用，不展开」，或删掉总结行的 riscv64。 — 依据: §2.7
- [P2] §1.0 — 节名是「问题与范围」，但讲什么只写了问题与 J1–J4，没有写范围边界；scope 明确排除的 01 篇交接载荷与 07 篇 Direct Map 在大纲里没有交代。 — 在 §1.0 补一句「本篇不重复 01 的交接机制；Direct Map 归 07，本篇只在接口处给指针」。 — 依据: scope:scope#排除范围, §1.0
- [P2] §1.1 — 四态模型里「页表后地址」依赖 §2.3 的恒等映射与高半，「kmain 入口」要到 §2.2；本节只锚了 kernel.lds 的 _kern_phys_base，第三、四态没有可检查的例子。 — 在 §1.1 给四态各一句「怎么建立见 §2.x」的指路（或补一个四态小例子），并把锚点限定为前两态的示范。 — 依据: §1.1, §2.3
- [P3] §2.7 — 「同构差异」把同构与差异并置，读者会停顿。 — 改成「同一语义下的实现差异」。 — 依据: §2.7

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — §本质 / 大纲原则, §Ch1 大纲（理论）
- §本质 / 大纲原则 OPEN — 依据: §2.7
- §构件声明 OK — §1.0, §2.1
- §Ch1 大纲（理论） OK — §1.0, §1.1
- §1.0 OPEN — 依据: §1.1
- §1.1 OPEN — 依据: §2.2, §2.3
- §Ch2 大纲（C 源码分析） OPEN — 依据: scope:scope#本篇主线, fact:fact#F4
- §2.1 OK — fact:fact#F1, §2.3
- §2.2 OK — fact:fact#F2, §2.1
- §2.3 OPEN — 依据: fact:fact#F3
- §2.7 OPEN — 依据: §2.2, §2.3

## Probes
- 盲重建: 先把「同一镜像四时刻」立成模型（链接器看见符号、装载器看见段体、页表看见运行期地址、kmain 看见入口），再按 C 证据逐时刻对账（kernel.lds 双基址与 AT() → head.S 入口寄存器 → pre_init 建恒等映射与高半、换栈），最后用 ARM32 入口收「实现各异、语义同一」。
- 依赖边: Ch2.3 → Ch2.1（高半控制流要先有物理/虚拟双基址）；Ch2.2 → Ch2.3（%eax/%ebx 正是 pre_init 的入参）；Ch2.7 → Ch2.2/Ch2.3（对照要拿 x86-32 的入口与映射事实）。
- 盲重建分歧: §Ch2 大纲（C 源码分析）— 重建里的「装载器按 p_paddr 放段」和「镜像尾/栈」两个节点在大纲中没有对应节，其余主干节序一致。
- 读者问句: §1.0 的 J1–J4 是什么；§1.1 的「页表后地址」怎么来；§2.1 之后装载器把段放哪；§2.3 的换栈跳 kmain 锚在哪；§2.7 为何从 2.3 跳号、riscv64 在哪节示意。
- 越界: 本篇越界无（交接载荷与 Direct Map 都未展开）；大纲越界为 §本质 的「三架构」未把 riscv64 标示意，以及 §2.7 总结行承诺的 riscv64 没有落点。
- 结构判定: 主干「四时刻模型 → C 证据 → ARM32 对照」成立；最强结构风险是 ML-2 装载侧缺节（P0），其次是 §2.3 锚点只覆盖半条控制流（P1）。
- 回读: §1.1 的第三、四态要回读到 §2.3/§2.2。
- 未读懂处: 「同构差异」的确切所指。
- 可删句: §2.7 的总结行若不再承诺 riscv64，可整行并入 §本质。
SUBAGENT WORK END
