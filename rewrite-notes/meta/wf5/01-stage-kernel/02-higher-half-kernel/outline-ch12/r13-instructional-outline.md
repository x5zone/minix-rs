<!-- wf5 {"body_sha": "ac74c6a2c506e24de29ea224e344a06f9fd4a4b39022393b3b53820d202d147f", "commit": "0b0e1833f42664ed475bc139ce1c1ddb5e210043", "dispatch": "ses_wf502higheoutline13instru6d93f295da68", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r13-7f1c6802/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r13", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P2] §2.3 — 「学会什么」与「教学要点」都要求说清「换栈与跳转的两种寻址」，但「讲什么」只列了指令序列，没有指明这两种寻址具体是什么（绝对地址还是相对位移、低地址还是高地址），教学要点无法执行、读者无法核对 — 在「讲什么」补一句点明两种寻址（如 `head.S` 属 `.unpaged_*` 低地址组，换栈写绝对高地址 `k_initial_stktop`，`call kmain` 用相对位移进入高半），并统一三处措辞 — 依据: §1.1, §2.3, fact:fact#F2, fact:fact#F3
- [P3] §2.7 — ARM32 换栈跳转序列从 `push {r1}` 直接跳到 `bx r2`，漏掉 `ldr r2, =_C_LABEL(kmain)`，读者看不出 r2 中的 kmain 地址从何而来 — 在 `bx r2` 前补上 `ldr r2, =_C_LABEL(kmain)` — 依据: §2.3, §2.7, fact:fact#F2
- [P3] §2.4 — 「讲什么」写 `_kern_size`/`_end`「见 §2.1」，而 §2.1 教学要点写「`_kern_size`/`_end` 归 §2.4」，两节互相指路且 §2.3 使用 `_kern_size` 时两处都还没有定义 — 把 `.bss` 段末 `__k_unpaged__kern_size`/`_kern_size`、`_end` 的定义补进 §2.1 并删去 §2.4 的「见 §2.1」，使 §2.3 首次使用前已有落点 — 依据: §2.1, §2.3, §2.4, fact:fact#F1
- [P3] §1.0 — J2 写「引导栈落在被映射的末段，落点见 §2.4」，但「引导栈」未在此定义、§2.3 用的是 `k_initial_stack`，且 §2.4 只讲 `_kern_size` 的映射长度，栈的位置实际在 §2.3 — 统一为「初始栈 `k_initial_stack`」，并把落点写成「栈位置见 §2.3、映射覆盖见 §2.4」 — 依据: §1.0, §2.3, §2.4, fact:fact#F3
- [P3] §构件声明 — 术语候选「恒等映射：开分页前取指的前提」把时间关系写得有歧义（易读成开分页之前取指），而 §2.4 的失败形态是 `vm_enable_paging` 开分页后缺项即取指缺页 — 改为「开分页后仍按低地址取指的前提」或「开分页前建立、开分页后取指仍可用的前提」 — 依据: §构件声明, §2.4, fact:fact#F3
- [P3] §1.1 — 四态中的「页表后地址」容易被读成「页表之后的地址」，实际指开分页后的运行期地址 — 改为「开分页后的地址」或「页表生效后的地址」，与 §2.4 用词一致 — 依据: §1.1, §2.4, scope:scope#本篇主线

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — scope:scope#本篇主线, scope:scope#越界检查, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, §本质 / 大纲原则
- §本质 / 大纲原则 OK — scope:scope#本篇主线, scope:scope#越界检查, §本质 / 大纲原则, §2.7
- §构件声明 OK — scope:scope#本篇主线, scope:scope#越界检查, §构件声明, §1.2, §2.8, §Ch3（不在本篇）
- §Ch1 大纲（理论） OK — scope:scope#本篇主线, scope:scope#纳入范围, §本质 / 大纲原则, §1.0, §1.1, §1.2
- §1.0 OK — scope:scope#本篇主线, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, §1.0
- §1.1 OK — scope:scope#本篇主线, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, §1.1
- §1.2 OK — scope:scope#本篇主线, §1.0, §1.1, §1.2
- §Ch2 大纲（C 源码分析） OK — scope:scope#本篇主线, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, §Ch2 大纲（C 源码分析）
- §2.1 OK — scope:scope#本篇主线, fact:fact#F1, §2.1, §2.4
- §2.2 OK — scope:scope#本篇主线, fact:fact#F4, §2.1, §2.2
- §2.3 OPEN — 依据: §1.1, §2.3, fact:fact#F2, fact:fact#F3
- §2.4 OK — scope:scope#本篇主线, fact:fact#F1, fact:fact#F3, §2.4
- §2.7 OK — scope:scope#越界检查, fact:fact#F2, §2.7, §本质 / 大纲原则
- §2.8 OK — scope:scope#本篇主线, §2.1, §2.2, §2.3, §2.4, §2.7, §2.8
- §Ch3（不在本篇） OK — scope:scope#越界检查, scope:scope#排除范围, §Ch3（不在本篇）

## Probes
- 前置缺口: §2.3/§2.4 — `_kern_size` 首次在 §2.3 出现，但 §2.1 把它推给 §2.4、§2.4 又指回 §2.1，读者需自行回填符号定义。
- 最强结构风险: §2.3 的换栈与跳转依赖 §2.4 才展开的高半映射；因 §1.0 的 J2/J3 与 §1.1 已先建立「映射先于进入」概念，且 §2.3 明确指向 §2.4，未构成依赖倒置。
- 结构判定: 节序链接→装载→入口→运行期映射成立，四时刻与 J1–J4 均有 C 落点，构件声明四项与三架构「实现各异、语义同一」均具备。
- 教学深度: Ch2 各节给出真实代码表达式、具体值与失败形态，Ch1 有可检查问法与范围边界；§2.3 的「两种寻址」是唯一未落地的教学点。
- 可删句: 未发现必须删除的空话或模板句。

SUBAGENT WORK END
