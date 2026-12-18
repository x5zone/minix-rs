<!-- wf5 {"body_sha": "a6c6f9bdd6ad69aec0311144eb7fb1104c22bd04c3ed33e1293545fe3ee50c34", "commit": "5f6d7c7988de651319229ec75f59af08cc1ffbec", "dispatch": "ses_wf502higheoutline12reader5c1e6d31c974", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r12-3acac611/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r12", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
（无）

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — scope:scope#本篇主线, §本质 / 大纲原则
- §本质 / 大纲原则 OK — scope:scope#本篇主线, scope:scope#越界检查
- §构件声明 OK — §Ch3（不在本篇）, §1.2
- §Ch1 大纲（理论） OK — §1.0, §1.1, §1.2
- §1.0 OK — §1.1, §2.1, §2.3
- §1.1 OK — §2.1, §2.2, §2.3, §2.4
- §1.2 OK — §1.0, §1.1
- §Ch2 大纲（C 源码分析） OK — §2.1, §2.2, §2.3, §2.4, §2.7, §2.8
- §2.1 OK — fact:fact#F1, §2.2
- §2.2 OK — fact:fact#F4, §2.1
- §2.3 OK — fact:fact#F1, fact:fact#F3
- §2.4 OK — fact:fact#F2, §2.3
- §2.7 OK — §2.3, §2.4
- §2.8 OK — §2.1, §2.2, §2.3, §2.4, §2.7
- §Ch3（不在本篇） OK — §构件声明, scope:scope#纳入范围

## Probes
盲重建分歧: 无。从「全篇本质 + 知识点清单」重建的节序为 Ch1 问题与不变量 → 四时刻 → 小结、Ch2 链接 → 装载 → 运行期映射与入口 → ARM32 对照 → 小结，与实际节序一致。
依赖边: 实际检验的依赖边 Ch2.1 → Ch2.2（§2.1 的 `AT()` 装载地址是 §2.2 装载侧 `LOADADDR` 对账的另一端）；Ch2.2 → Ch2.3（§2.3 高半映射覆盖的正是 §2.2 装入的镜像）。
节序对比: 无分叉。§2.1 → §2.2 → §2.3 → §2.4 → §2.7 → §2.8 与依赖图要求的位置一致。
大纲读者问句: §1.0 读者会问四时刻是什么，§1.1 随即展开；§2.3④ 读者会问入口寄存器约定，§2.4 补上且 §2.3 已就地标明 %eax=kinfo；均在相邻节内闭合，无跨节悬空。
越界: 无。§2.7 只对照 x86-32 与 ARM32 的真实入口，riscv64 只标注示意；01 篇交接载荷与 07 篇 Direct Map 只作边界指路。
最强结构风险: §2.3 与 §2.4 双向指路（§2.3④ 引用 §2.4 的入口寄存器，§2.4 末尾引用 §2.3④ 的换栈）；仍成立的理由是 §2.3 已就地给出 %eax=kinfo，读者不必先读 §2.4 即可重建 §2.3 的控制流。
结构判定: 节序与依赖图一致，无依赖出现在使用之后；构件声明四项（章角色、小结理由、术语必要、失败对照只在 Ch3）均成立。
回读: §2.3④ 与 §2.4 需回读一次，但不构成阻断。

SUBAGENT WORK END
