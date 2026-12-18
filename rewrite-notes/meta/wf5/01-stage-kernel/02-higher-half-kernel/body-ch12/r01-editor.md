<!-- wf5 {"body_sha": "913aa60139646bc787d9d2eac3c1f2f3ec31f3c7e83ebc876826f780b87b12cc", "commit": "87ff43cc746f7c20980de43efb16a7825aff6a7f", "dispatch": "ses_wf502highebodych101editora31164d1f94f", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r01-c9c6c29f/artifact/body-ch12-86a4a3d7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r01-c9c6c29f/editor.prompt.md": 1.0}, "role": "editor", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P1] §1.1 — 表格「摆放」行「外部装载器或自引导面」中「自引导面」是临时生造词，中文技术书没有这种说法 — 改为「外部装载器或树内自引导路径（自行装载镜像的引导器）」 — 依据: outline-ch12:§1.1, outline-ch12:§1.0
- [P2] §1.1 — 四时刻表的「判据」列在 §1.2 定义之前就引用 J1–J4，与大纲「§1.0 先界定不变量、§1.1 再展开四时刻」的顺序相反 — 把 J1–J4 定义移到 §1.1 前，或把判据列改成文字描述并加前向指路 — 依据: outline-ch12:§1.0, outline-ch12:§1.1
- [P2] §1.2 — Ch1 理论章混入项目标识符、Rust 名与测试判定语：`check-layout.sh` 的 L4/L5/L9、`kernel_boot_stack_*`、`HigherHalf`、`enable`、`PASS`，以及 §1.1 表的 `riscv64`/`x86_64`/`aarch64` 测试载体表述 — 把这些实现与测试细节移出 Ch1 或改写为纯语义描述，Ch1 只保留四时刻模型与 J1–J4 — 依据: outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.2
- [P1] §1.3 — 大纲声明 Ch1 失败对照为「无（失败对照归 Ch3 设计章）」，正文却在 §1.3 末尾以「失败现场如下」加「可用以下命令复算」独立成块保留了同一构件功能 — 删除该独立块；若需教学反例，并入 §1.1/§1.2 正文的局部失败形态，不保留独立构件 — 依据: outline-ch12:§构件声明, outline-ch12:§1.2
- [P2] §1.3 — 大纲 §1.0 承诺写明「Direct Map 归 07 篇，本篇只在接口处给指针」，§1.3 的范围表未列这一边界，fact F3 的边界提示正文无落点 — 在范围表补一行「Direct Map 完整机制 → `07-cross-space-init`，本篇只在接口处给指针」 — 依据: outline-ch12:§1.0, fact:fact#F3
- [P2] §1.3 — 章末「术语」小节把前文已行内定义的 VMA/LMA、平移量、高半/低半、恒等映射、换栈再列一遍（§2.6 同形），属 TR-6 不主张的章末术语表形态并把知识重复收费 — 删除两处「术语」小节，保留行内首次定义，确有漏定义就补在首次出现处 — 依据: outline-ch12:§构件声明, outline-ch12:§1.2
- [P2] §1.0 — 章首导语已陈述本章总问题，§1.0「问题入口」整段几乎复述同一段话并另列「阅读本节前需要以下基础」，与 §2.0 再次重复前置基础 — 删除重复的问题入口，把必要前置基础并入章首导语或只保留一处全篇基础说明 — 依据: outline-ch12:§1.0, §1
- [P2] §2.0 — 本章开头的散文已交代 C 树是真值来源，§2.0 的「问题入口」与「阅读本节前需要以下基础」又把同一段话和 §1.0 的前置基础重说一遍 — 压成一句承接句，删除重复的问题入口与前置基础清单 — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.1
- [P1] §2.1 — 「供料方是……供 `.usermapped_glo`」中的「供料方」是直译/生造词，「通常没有 DRAM 背书」中的「背书」是英文 backed by 的字面搬用，均非中文技术书通行表达 — 分别改为「提供者/来源」与「通常没有对应的 DRAM 支撑」 — 依据: outline-ch12:§2.1, fact:fact#F1
- [P2] §2.1 — 第 232 行「这个算式本篇首次在此处给出（01 篇只给出两个基址常量、未做这次除法）」是写作过程元注释，且「在它的来源是」有笔误 — 删去元叙述并改写为「它的来源是链接脚本的第一行常量」，复算命令只保留在代码围栏或诊断章 — 依据: outline-ch12:§2.1, fact:fact#F1
- [P1] §2.2 — 大纲 §2.2 承诺的 ELF 程序头与段装载（`loadfile_elf32.c` 按 `PT_LOAD` 与 `p_flags` 筛选、以 `p_vaddr` 读入、`LOADADDR(p_vaddr)` 与 `p_paddr` 对账，fact F4）在 Ch2 无对应内容，§2.2 改讲 Makefile 改名名单，主线 ML-2 的装载侧断链 — 补写 §2.2 或在 §2.1/§2.6 增加装载器一节，讲清 `PT_LOAD` 筛选、读入目标与 `LOADADDR`/`p_paddr` 对账并带 `loadfile_elf32.c` 锚点 — 依据: fact:fact#F4, outline-ch12:§2.2
- [P2] §2.2 — 第 184 行把一个项目符号写成三条 `awk`/`grep` 复算命令加口径说明的长段，读者操作指令打断正文且难以核对 — 把命令移到代码围栏或 §6 诊断章，正文只留对象总数与结论 — 依据: outline-ch12:§2.2, fact:fact#F1
- [P1] §2.3 — 大纲 §2.4/§2.7 承诺的入口寄存器约定（`%eax` 放 `MULTIBOOT_INFO_MAGIC`、`%ebx` 指向 `multiboot_info`、魔术值不符时 `pre_init` 断言失败；ARM32 以 `r0`/`r1` 传入 `pre_init`）未落地，§2.3 只从 `pre_init` 返回之后讲起，fact F2 无正文落点 — 在 §2.3 开头补 `multiboot_init` 入口到 `pre_init` 的 x86-32 寄存器约定与失败形态，并补 ARM32 `r0`/`r1` 对照，带 `head.S`/`pre_init.c` 锚点 — 依据: fact:fact#F2, outline-ch12:§2.4, outline-ch12:§2.7
- [P2] §2.3 — 第 2 条逐行解码（终止槽）一段混入 C 回溯器、Rust `stacktrace.rs`、帧指针编译选项与防环边界，超载并偏离 C 入口主线 — 只保留终止槽与 C 侧 EBP 清零，Rust 回溯细节压成一句指路 §4.4 — 依据: outline-ch12:§2.3, outline-ch12:§2.7
- [P2] §2.4 — 大纲 §2.3 与 fact F1 的镜像尾（`.bss` 内 `__k_unpaged__kern_size`/`_kern_size`、段末 `_end`）在本篇只用一句转指 01 篇 3.5 节，未交代定义与 `pg_mapkernel` 的 4MB 向上取整关系，ML-2「镜像尾」落点不足 — 在 §2.4 的 `pg_mapkernel` 解码中补 `_kern_size`/`_end` 的链接脚本定义、锚点与取整推导 — 依据: fact:fact#F1, outline-ch12:§2.3
- [P2] §2.4 — §2.4.1 三张位/掩码/常量表逐项罗列本路径未使用的 `READ`/`ACC`/`DIRTY`/`GLOBAL`/`OFFSET_MASK`/`PT_ENT_MASK` 与地址宏，偏参考手册化并稀释主线 — 只留 §2.4 论证实际用到的位与常量，其余删去或移入 Ch7 参见 — 依据: outline-ch12:§2.3, outline-ch12:§2.4
- [P2] §2.5 — 结论段用「这条依据链只在本篇给全……它的 §3.4.1 反向指向本篇的结论，两篇的结论一致」做跨文档互证，属取证腔与过程叙述 — 删去两篇互证的过程话术，只留落点结论与源码锚点 — 依据: outline-ch12:§2.3, outline-ch12:§2.7
- [P1] §2.6 — 大纲声明 Ch2 失败对照为「无（失败对照归 Ch3 设计章）」，正文却在 §2.6 末尾以「失败现场如下」加「可用以下命令复算」独立成块保留了同一构件功能 — 删除该独立块；若需教学反例，并入 §2.1–§2.5 正文的局部失败形态，不保留独立构件 — 依据: outline-ch12:§构件声明, outline-ch12:§2.8

## Verdicts
- §1 OK — 对照: outline-ch12:§Ch1 大纲（理论）, §1
- §1.0 OPEN — 依据: outline-ch12:§1.0, §1
- §1.1 OPEN — 依据: outline-ch12:§1.1, outline-ch12:§1.0
- §1.2 OPEN — 依据: outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.2
- §1.3 OPEN — 依据: outline-ch12:§构件声明, outline-ch12:§1.2
- §2 OK — 对照: outline-ch12:§Ch2 大纲（C 源码分析）, §2
- §2.0 OPEN — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.1
- §2.1 OPEN — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.2 OPEN — 依据: fact:fact#F4, outline-ch12:§2.2
- §2.3 OPEN — 依据: fact:fact#F2, outline-ch12:§2.4, outline-ch12:§2.7
- §2.4 OPEN — 依据: fact:fact#F1, outline-ch12:§2.3, outline-ch12:§2.4
- §2.5 OPEN — 依据: outline-ch12:§2.3, outline-ch12:§2.7
- §2.6 OPEN — 依据: outline-ch12:§构件声明, outline-ch12:§2.8

## Probes
- 结构判定: Ch1 理论章与 Ch2 源码章骨架大体成立，但 §1.0/§2.0 旧式问题入口重复章首导语，§2.4.1 偏参考手册化。
- 未读懂处: §2.2 第 184 行嵌入的 awk/grep 复算命令与 §2.3 第 2 条回溯长段首读需反复回看。
- 可删句: §1.3 第 64 行「本篇反复出现“高地址”这个词……」重复 §1.1 已建立的符号值与可访问性区分。
- 回读: §1.1 四时刻表的 J1–J4 判据要翻到 §1.2 才知道定义，建议前置定义。
- 取证腔: §2.1/§2.5 出现「本篇首次在此处给出」「两篇的结论一致」等过程与互证口吻。
- 构件落地: 大纲声明 Ch1/Ch2 失败对照为无，正文两处「失败现场如下」保留了该构件功能。
- 角色自评: 已按 editor 角色核对详细度、章首段、构件声明、中文惯用法与参考手册化风险。

SUBAGENT WORK END
