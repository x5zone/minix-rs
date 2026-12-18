<!-- wf5 {"body_sha": "6d72d716aed7da2bdaab7cee8a1e98747866d18400cecfb0a051e7c6d030b126", "commit": "4771337a52a48eaeece3454a7d7bccf897e64b78", "dispatch": "ses_wf502higheoutline07reader15da03a5dca6", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r07-2dd644f5/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r07", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P2] §构件声明 — Ch1/Ch2 声明「小结=需要」但两部分节序都没有小结节，Ch1 术语候选的 PT_LOAD 也从未在 Ch1 节序出现，落地门会判红 — Ch1/Ch2 末尾各补小结节（≥3 行实质内容并引用本篇事实），并把 PT_LOAD 移出 Ch1 行或写进 §1.1 的装载器时刻。依据: §02-higher-half-kernel — Ch1&&Ch2 大纲
- [P3] §2.7 — ARM32 换栈一句写「ldr sp, =k_initial_stktop、push {r1}、bx r2」，省掉了 push 前的 mov r1, #0，读者会把 r1 当成 pre_init 的 argv — 写成「mov r1, #0 后 push {r1}（终止栈）、ldr r2, =kmain 后 bx r2」。依据: fact:fact#F2
- [P3] §2.7 — riscv64「仅作示意、不展开移植」在字段外的孤立句、讲什么、教学要点和三架构行重复四次，且孤立句不属于四字段结构 — 只保留一次（讲什么末尾或三架构行），删掉其余重复。依据: §02-higher-half-kernel — Ch1&&Ch2 大纲
- [P3] §2.3 — 四步摘要的③只写「映射先于 vm_enable_paging」，漏掉两者之间 pre_init 的 pg_load（装 CR3），按「重建控制流」的学会什么会缺一步 — ③ 写成「pg_mapkernel → pg_load 装 CR3 → vm_enable_paging」。依据: fact:fact#F3

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — §本质 / 大纲原则, scope:scope#本篇主线
- §本质 / 大纲原则 OK — scope:scope#本篇主线, fact:fact#F1
- §构件声明 OPEN — 依据: §02-higher-half-kernel — Ch1&&Ch2 大纲
- §Ch1 大纲（理论） OK — scope:scope#本篇主线, fact:fact#F1
- §1.0 OK — scope:scope#本篇主线, §本质 / 大纲原则
- §1.1 OK — fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §Ch2 大纲（C 源码分析） OK — scope:scope#本篇主线, fact:fact#F1, fact:fact#F4
- §2.1 OK — fact:fact#F1
- §2.2 OK — fact:fact#F2
- §2.3 OK — fact:fact#F3
- §2.4 OK — fact:fact#F4
- §2.7 OK — fact:fact#F2, fact:fact#F3
- §Ch3（不在本篇） OK — scope:scope#排除范围, scope:scope#越界检查

## Probes
- 盲重建: 只按本质与知识点清单，我重建的章结构是「问题与范围（四时刻、J1–J4）→ 四时刻模型 → 链接/装载双身份对账 → 进入高半控制流 → ARM32 入口对照」。
- 依赖边: Ch2.1 → Ch2.4（§2.4 的 LOADADDR 对账要用 §2.1 的 _kern_offset/AT()）；Ch2.2 → Ch2.3 → Ch2.7。
- 盲重建分歧: §2.4 与 §2.1 之间隔着 §2.2/§2.3；我把链接与装载对账重建为相邻两节，其余节序一致，当前顺序不违反依赖边，代价只是 §2.4 要回指 §2.1。
- 读者问句: §1.0 用高半组/unpaged 组时分组说明要到 §2.1；§2.2 的 pre_init 全貌要到 §2.3；§1.1 的 LMA 到 §2.4 才有 p_vaddr/p_paddr 的区分。
- 结构判定: 全部依赖边正序，无依赖后置；最强结构风险是 §2.1 只走通 .text（高半组），unpaged 组靠双基址隐含推得，仍可接受。
- 越界检查: 未见 01 篇交接载荷或 07 篇 Direct Map 的完整机制；riscv64 只标注示意；失败对照只在 Ch3。

SUBAGENT WORK END
