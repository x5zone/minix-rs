<!-- wf5 {"body_sha": "e4ad3343da4757a048deb4b7d9101ca64561f3aa24ca11830a3f61655cece280", "commit": "55f8d2359786d3a3b33986e5fa1ea0e72d7555d6", "dispatch": "ses_wf502higheoutline01editor803dae872e0b", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r01-9407978d/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r01", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P1] §1.0 — 以 J1–J4 指代不脱节问题，但全篇没有一节定义 J1–J4，读者无法知道这四条是什么（依赖倒置：用了未讲的概念） — 在 §1.0 用一句给出 J1–J4 各指哪条对账不变量，或改称「四条对账不变量」并在 §1.1 展开时逐一命名 — 依据: §Ch1 大纲（理论）, §1.1
- [P1] §Ch2 大纲（C 源码分析） — Ch2 只有链接脚本双基址、入口寄存器、pre_init 三节，主线 ML-2 点名的装载侧（PT_LOAD、p_vaddr/p_paddr，fact F4）与镜像尾（_kern_size/_end）没有任何一节承接，构件声明里的 PT_LOAD、p_vaddr/p_paddr 因此悬空 — 在 §2.1 之后补一节（如 §2.4 ELF 程序头与段装载），用 loadfile_elf32.c 讲 PT_LOAD 筛选、p_vaddr 作读入目标、p_paddr 记录，并把镜像尾对账并入 §2.1 或该节 — 依据: scope:scope#本篇主线, fact:fact#F4
- [P2] §1.1 — §1.0 与 §1.1 都在讲四个时刻，§1.0 的「能说出四个时刻各自靠什么身份存在」与 §1.1 的「能把一个 ELF 文件对应到四个不同时刻」是同一能力，两节没有分工，§1.1 还复用了 §2.1 的 kernel.lds 锚点 — 让 §1.0 只界定问题与范围，四时刻的展开全部留在 §1.1，并把 §1.1 的学会什么改成可检验的具体产出（例如为一枚 ELF 文件标出四个时刻各自的地址来源） — 依据: §1.0, §Ch1 大纲（理论）
- [P2] §2.7 — §2.7 只写 ARM32 与 x86-32 的入口对照，篇末三架构行却把 riscv64 示意路径记在 §2.7 名下，节内容与全篇声明不一致 — 对齐两处：§2.7 名下只留 ARM32/x86-32，riscv64 只在一句「示意」里说明契约如何适用，不展开移植细节 — 依据: §Ch2 大纲（C 源码分析）, §本质 / 大纲原则
- [P3] §构件声明 — 构件声明仍是全篇一份四字段，未按模板裁决 ⑤ 写成逐章表格，Ch1 与 Ch2 对小结、术语候选的需求无法分别表达 — 改成 Ch1、Ch2 各一行的四列表格（章首第一句、小结、术语候选、失败对照），或说明两章共用同一份声明的理由 — 依据: §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — 对照 §本质 / 大纲原则, §Ch1 大纲（理论）, §Ch2 大纲（C 源码分析）
- §本质 / 大纲原则 OK — 对照 §02-higher-half-kernel — Ch1&&Ch2 大纲, scope:scope#本篇主线
- §构件声明 OK — 对照 §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则
- §Ch1 大纲（理论） OK — 对照 §1.0, §1.1, fact:fact#F2
- §1.0 OPEN — 依据: §Ch1 大纲（理论）, §1.1
- §1.1 OPEN — 依据: §1.0, §Ch1 大纲（理论）
- §Ch2 大纲（C 源码分析） OPEN — 依据: scope:scope#本篇主线, fact:fact#F4
- §2.1 OK — 对照 §Ch2 大纲（C 源码分析）, fact:fact#F1
- §2.2 OK — 对照 §2.1, fact:fact#F2
- §2.3 OK — 对照 §2.2, fact:fact#F3
- §2.7 OPEN — 依据: §Ch2 大纲（C 源码分析）, §本质 / 大纲原则

## Probes
- 结构冗余: §1.0 与 §1.1 都讲四个时刻且学会什么同义，§1.1 的 kernel.lds 锚点也与 §2.1 重复。
- 范围越界: 未发现：Direct Map 只在 fact F3 里声明归 07 篇，Ch1/Ch2 没有展开，也没有把 01 篇的交接载荷机制写进来。
- 教学要点可执行性: §2.2 的「强调寄存器是跨时刻交接的载体」偏口号，建议加一句让学生复述 %eax/%ebx 各携带什么。
- 三架构对照: x86-32 的 Multiboot 与 earm 的 bootargs 两条真实路径在大纲里没有点名，§2.7 只写 ARM32，riscv64 只应作示意。
- 回读: §2.3 的「先讲恒等映射的作用，再讲换栈跳高半」顺序成立，因为 pg_identity 先让物理地址可用，换栈才可能跳到高半。

SUBAGENT WORK END
