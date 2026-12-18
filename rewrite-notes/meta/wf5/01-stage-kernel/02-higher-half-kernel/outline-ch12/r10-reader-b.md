<!-- wf5 {"body_sha": "2530a7f55efe0746ba363ab808b4202fabaa72eac94629559c002b42a246acd0", "commit": "c8a43c98d81128cdabf9c6334f46e007c81b2985", "dispatch": "ses_wf502higheoutline10reader06786f90bf84", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r10-4a6e196c/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r10", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P2] §2.4 — §2.4 讲入口寄存器却排在 §2.3 之后，而 §2.3 步骤④已用 `%eax`（kinfo）换栈并 `call kmain`，读者到 §2.4 只看到 `%eax`=魔术值，同一寄存器的入口值与返回值对不上。最小修法：§2.4 补「入口 `%eax`=魔术值；`pre_init` 返回时 `%eax`=kinfo」，§2.3 步骤④回指本节。依据: §2.3, §2.4
- [P3] §Ch2 大纲（C 源码分析） — 节号从 §2.4 跳到 §2.7，并写着「§2.5–§2.6 不设节」，读者会以为漏了两节。最小修法：编号可动就把 §2.7/§2.8 重编号为 §2.5/§2.6；编号由上游固定则删去这句过程说明并注明沿用上游编号。依据: §Ch2 大纲（C 源码分析）, §2.7
- [P3] §2.7 — x86 对照括注把 `pre_init` 入口压栈（`%ebx`/`%eax`）与换栈后的压栈（`$0`/`%eax`）压成一句，容易被读成同一处。最小修法：拆成「入口：`%ebx`/`%eax` → `pre_init`；返回：`%eax`=kinfo，换栈 `push $0`/`push %eax` → `call kmain`」。依据: §2.3, §2.4, §2.7

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — §02-higher-half-kernel — Ch1&&Ch2 大纲, §本质 / 大纲原则, scope:scope#本篇主线, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §本质 / 大纲原则 OK — §本质 / 大纲原则, scope:scope#本篇主线, §1.0
- §构件声明 OK — §构件声明, §Ch1 大纲（理论）, §Ch2 大纲（C 源码分析）, §Ch3（不在本篇）
- §Ch1 大纲（理论） OK — §Ch1 大纲（理论）, §1.0, §1.1, §1.2
- §1.0 OK — §1.0, scope:scope#本篇主线, §1.1
- §1.1 OK — §1.1, §2.1, §2.2, §2.3, §2.4
- §1.2 OK — §1.2, §1.1, §2.8
- §Ch2 大纲（C 源码分析） OK — §Ch2 大纲（C 源码分析）, §2.1, §2.2, §2.3, §2.4, §2.7, §2.8
- §2.1 OK — §2.1, fact:fact#F1, scope:scope#本篇主线
- §2.2 OK — §2.2, fact:fact#F4, §2.1
- §2.3 OK — §2.3, fact:fact#F3, §2.1, §2.4
- §2.4 OPEN — 依据: §2.3, §2.4
- §2.7 OK — §2.7, §2.3, §2.4, fact:fact#F2
- §2.8 OK — §2.8, §2.1, §2.2, §2.3, §2.4, §2.7
- §Ch3（不在本篇） OK — §Ch3（不在本篇）, scope:scope#排除范围, scope:scope#越界检查

## Probes
- 盲重建: 只给本质与知识点清单时，我重建为 Ch1 问题与 J1–J4 → 四时刻 → 小结；Ch2 链接双基址与 AT() → ELF 段装载 → 恒等映射/高半/开分页/换栈跳转 → 入口寄存器 → ARM32 对照 → 小结。
- 依赖边: 实际检验 §2.1 → §2.2（AT() 与 p_paddr 对账）、§2.1 → §2.3（_kern_size）、§2.3 → §2.4（%eax 的入口/返回）、§2.3 → §2.7（x86 换栈跳转被 ARM 对照回指）。
- 盲重建分歧: §2.4 的入口寄存器是用栈前的状态，实际却排在 §2.3 换栈跳转之后，读者必须回读；已按 [P2] 报出。
- 大纲读者问句: §1.0「四时刻是什么」→§1.1；§1.1「VMA/LMA 怎么分」→§2.2；§2.1「AT() 对到装载哪一步」→§2.2；§2.2「掩码后为何等于 p_paddr」→§2.1；§2.3「%eax 里的 kinfo 是谁放的」→§2.7；§2.4「返回后 %eax 还是魔术值吗」→§2.7。
- 越界检查: 未发现越界或漏项；Direct Map 只在接口处给指针（§1.0、§2.3），KernelInfo 内容归 01 篇（§2.4），失败对照声明在 Ch3（章末），三架构对照落在 C 侧且 riscv64 明标示意（§2.7、章末）。
- 构件声明四项: 章首第一句给出章角色；小结理由可由 §1.2/§2.8 核对；术语候选四项都在正文出现；失败对照只在 Ch3（§2.1–§2.4 的失败形态是局部教学反例）。
- 最强结构风险: §2.4 与 §2.3 的寄存器次序；不判 H1，因为 §2.3 的控制流仍可独立重建，缺的是 %eax 两个时刻的对账，已按 P2 报出。
- 小结锚点: §1.2/§2.8 复用前节锚点属于回收而非新增事实，不判问题。

SUBAGENT WORK END
