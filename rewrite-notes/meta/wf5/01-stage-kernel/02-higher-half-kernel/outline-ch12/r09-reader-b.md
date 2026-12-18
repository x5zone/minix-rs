<!-- wf5 {"body_sha": "2e4e0c788d1088fba42a28746c08f53d7cde1ed6a4d1b5dc51d11c946cb5ed49", "commit": "65639daaa8ed5e9b4b44021196d21422d4af763b", "dispatch": "ses_wf502higheoutline09reader5c9ba94b5f14", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r09-8cce4684/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r09", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P3] §Ch2 大纲（C 源码分析） — Ch2 引言括注里的「节号沿用原大纲」是迭代叙事/过程痕迹，且「各节点名 J1–J4 的 C 落点」说法含混。 — 最小修法：删去「沿用原大纲」，改为直接说明本章按主题编排（§2.1 链接脚本、§2.2 入口寄存器、§2.3 pre_init、§2.4 ELF 程序头与段装载、§2.7 ARM32 对照；§2.5–§2.6 不在本篇范围），并写「各节给出 J1–J4 的 C 落点」。 — 依据: §Ch2 大纲（C 源码分析）, §本质 / 大纲原则
- [P3] §2.7 ARM32 对照 — 讲什么里「`int argc, char **argv`」是对 earm pre_init 签名的事实断言，但本节代码锚点只有两个 head.S。 — 最小修法：在代码锚点补 `minix3/minix/kernel/arch/earm/pre_init.c:pre_init`。 — 依据: §2.7 ARM32 对照, §2.2

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — §本质 / 大纲原则, scope:scope#本篇主线, fact:fact#F1
- §本质 / 大纲原则 OK — scope:scope#本篇主线, scope:scope#纳入范围, fact:pre
- §构件声明 OK — §Ch1 大纲（理论）, §Ch2 大纲（C 源码分析）, §Ch3（不在本篇）
- §Ch1 大纲（理论） OK — §1.0, §1.1, §1.2, scope:scope#本篇主线
- §1.0 OK — §本质 / 大纲原则, scope:scope#本篇主线
- §1.1 OK — §1.0, fact:fact#F1, fact:fact#F3
- §1.2 OK — §1.0, §1.1
- §Ch2 大纲（C 源码分析） OK — §Ch1 大纲（理论）, fact:pre
- §2.1 OK — §1.0, fact:fact#F1
- §2.2 OK — §1.0, fact:fact#F2
- §2.3 OK — §1.0, §2.1, fact:fact#F1, fact:fact#F3
- §2.4 OK — §2.1, fact:fact#F4
- §2.7 OK — §2.2, §2.3, fact:fact#F2
- §2.8 OK — §2.1, §2.4, §2.7
- §Ch3（不在本篇） OK — §构件声明, scope:scope#越界检查

## Probes
- 盲重建分歧: 无；重建节序 Ch1.0→Ch1.1→Ch1.2→Ch2.1→Ch2.2→Ch2.3→Ch2.4→Ch2.7→Ch2.8 与实际一致，实际检验的依赖边是 Ch2.4 → Ch2.1。
- 分叉后果: 无；若把 §2.4 移到 §2.1 之前，读者无法解释 LOADADDR 掩码值为何等于 p_paddr。
- 读者问句 §1.0: 高半组与 unpaged 组怎么分当时不知道；§1.0 已写明「分组见 §2.1」，属显式前向指路，不构成依赖倒置。
- 读者问句 §1.1: 第三、四态怎么建立当时不知道；已写明 §2.2/§2.3，属显式前向指路。
- 读者问句 §2.3: 无；_kern_size 的来源与栈在映射范围内都在本节内交代。
- 读者问句 §2.4: 无；掩码对账所需的 AT() 已在 §2.1 给出。
- 读者问句 §2.7: 无；两架构细节依赖的 §2.2/§2.3 都在前面。
- 越界: 无；riscv64 三处均标「示意」，Direct Map 与 01 篇交接载荷都只指路，失败对照只在 Ch3。
- 最强结构风险: Ch1 多处前向指路 §2.1–§2.4；仍成立因为 J1–J4 在 §1.0 已自足定义，Ch1 只建模型，Ch2 才给 C 落点。
- 结构判定: SOUND。

SUBAGENT WORK END
