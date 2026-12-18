<!-- wf5 {"body_sha": "8f73d2202a1fe68eda36b6f84da274d32bc7952950140f3f500e784cd6ee16e2", "commit": "e3bb8f86b3b1350e0602ba9f574db8417024a755", "dispatch": "ses_wf502higheoutline03instru021a1ae47967", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r03-64fc4506/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r03", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings

- [P3] §2.2 head.S 入口寄存器 — 教学要点写「失败形态见 §2.3」，但本节讲什么已经给出魔术值不符的断言失败，§2.3 讲的是映射次序失败，指路会把读者送错节 — 把教学要点改成「失败形态是魔术值不符断言失败；映射次序的失败形态归 §2.3」。
- [P3] §2.3 pre_init 与高半 — 代码锚点只列了 `vm_enable_paging`，而讲什么里的 1024×4MB 恒等映射、PWT/PCD 非缓存、`_kern_size` 按 4MB 向上取整分别落在 `pg_identity`/`pg_mapkernel`，现有锚点核对不到这些主张 — 补 `minix3/minix/kernel/arch/i386/pg_utils.c:pg_identity` 与 `minix3/minix/kernel/arch/i386/pg_utils.c:pg_mapkernel` 两个锚点。
- [P3] §2.7 ARM32 对照 — 讲什么写「ARM32 `head.S` 以 `r0` 传入后 `bl pre_init`」，但 `minix3/minix/kernel/arch/earm/pre_init.c:pre_init` 的签名是 `(int argc, char **argv)`，入参在 r0/r1，r0 在返回后才是 `kinfo` 指针并传给 `kmain`，只写 r0 会让正文讲不清入参与返回值 — 改成「以 r0/r1 传入 argc/argv 后 bl pre_init，返回的 kinfo 指针留在 r0 传给 kmain」。

## Verdicts

- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — 依据: §本质 / 大纲原则, scope:scope#本篇主线
- §本质 / 大纲原则 OK — 依据: scope:scope#本篇主线, scope:scope#越界检查
- §构件声明 OK — 依据: §本质 / 大纲原则
- §Ch1 大纲（理论） OK — 依据: §本质 / 大纲原则, fact:fact#F1
- §1.0 OK — 依据: scope:scope#本篇主线, scope:scope#排除范围
- §1.1 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §Ch2 大纲（C 源码分析） OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §2.1 OK — 依据: fact:fact#F1
- §2.2 OK — 依据: fact:fact#F2
- §2.3 RESOLVED — F-67e459e30e30 — "对整张页目录（1024×4MB）做恒等映射，`mem_high_phys` 以上的项标 PWT/PCD 非缓存；失败形态是恒等映射缺项时 `vm_enable_paging` 后取指即缺页"
- §2.4 OK — 依据: fact:fact#F4
- §2.7 OK — 依据: fact:fact#F2, §2.3
- §Ch3（不在本篇） OK — 依据: scope:scope#越界检查

## Probes

- 前置缺口: §2.7 的 ARM32 入口（`minix3/minix/kernel/arch/earm/head.S:multiboot_init` → `pre_init(argc, argv)`）在 fact 中没有条目，fact#F2 只覆盖 x86-32 的 `%eax`/`%ebx`；正文要写 ARM32 入参只能回 C 源核对。
- 最强结构风险: §1.0 一节同时承载四时刻、J1–J4 与 01/07 范围边界，是全篇工作记忆负荷最高处；仍判成立，因为 §1.1 立刻把四个时刻逐一展开成地址来源，Ch2 的 §2.1/§2.3/§2.4 又把 J1–J4 回挂到具体节，读者可按块消化而不是悬空记名字。
- 未读懂处: 无；必读集全部读完，C 侧只按锚点核对。
- 可删句: 无。
- 回读: §2.3 的 J2/J3/J4 括注与 §1.0 的 J2–J4 定义一一对应，回读一致。
- 结构判定: SOUND（无 P0/P1/P2；三条 P3 为指路、锚点与措辞级）。

SUBAGENT WORK END
