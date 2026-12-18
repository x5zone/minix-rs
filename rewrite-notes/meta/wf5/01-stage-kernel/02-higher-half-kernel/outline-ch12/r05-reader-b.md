<!-- wf5 {"body_sha": "73bfcb8faa1d378e2a1abac06fa8f098568306a9ba9003c30d4aa710151806fa", "commit": "6f43a4ba9f238c16d3d6d66b5ff2e403c9bbb2f5", "dispatch": "ses_wf502higheoutline05reader92a761575163", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch12/r05-73066b7a/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r05", "rules": "cfea16e1578182cf", "unit": "outline-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "scope": "e0471cbe76f0ad87414a5646fee9b91a51fe6f46e79bf4102a2f6f9e4b3ca830"}} -->
## Findings
- [P2] §2.7 — 学会什么承诺并列「入口寄存器与换栈跳转的两处差异」，讲什么却只给了 x86-32 的换栈（`mov $k_initial_stktop, %esp`、`push $0`、`call kmain`），ARM32 侧止于「kinfo 在 r0 再传给 kmain」，缺 `ldr sp, =k_initial_stktop`、`push {r1}`、`bx r2`，换栈那一处无法并列回答。最小修法：在 §2.7 讲什么的 ARM32 半句补这三条指令。依据: §2.7、scope#越界检查
- [P2] §1.0 — J1 写成「同一组可加载段 `vaddr − paddr` 相等」，但从未定义「同一组」：kernel.lds 在 `. += _kern_offset` 之前还有 `.unpaged_text/.unpaged_data/.unpaged_bss`，这组 VMA=LMA（平移 0），高半组才是 `_kern_offset`，读者会把整份镜像当成单一平移。最小修法：J1 括注写清两组（高半组 = `_kern_offset`；unpaged 组 = 0；各自组内一致）。依据: scope#本篇主线、fact#F1
- [P3] §1.1 — 第一态写「链接符号 VMA（§2.1）」，代码锚点却只有 `_kern_phys_base`（LMA/物理基址）；补 `_kern_vir_base` 才能核对 VMA。

## Verdicts
- §02-higher-half-kernel — Ch1&&Ch2 大纲 OK — 对照 scope#本篇主线、scope#越界检查
- §本质 / 大纲原则 OK — 对照 scope#本篇主线、scope#越界检查
- §构件声明 OK — 对照 scope#越界检查、scope#本篇主线
- §Ch1 大纲（理论） OK — 对照 scope#本篇主线、fact#F1
- §1.0 OPEN — 依据: scope#本篇主线
- §1.1 OK — 对照 fact#F1、fact#F2
- §Ch2 大纲（C 源码分析） OK — 对照 scope#纳入范围、fact#F3
- §2.1 OK — 对照 fact#F1
- §2.2 OK — 对照 fact#F2
- §2.3 OK — 对照 fact#F3
- §2.4 RESOLVED — F-cc19777db951 — "掩码后的值等于 `p_paddr`"
- §2.7 OPEN — 依据: scope#越界检查
- §Ch3（不在本篇） OK — 对照 scope#越界检查

## Probes
- 盲重建分歧: 无。只凭本质句与知识点清单，我重建的顺序是 Ch1 先立四时刻与 J1–J4，再 Ch2 依次给链接双基址（§2.1）、入口寄存器（§2.2）、开分页与换栈（§2.3）、ELF 装载对账（§2.4）、两架构入口对照（§2.7）；与实际节序一致，实际检验的依赖边是 §2.1 → §2.4（AT() 双基址先于装载对账）与 §2.2 → §2.3（kinfo 在 %eax 先于换栈传入 kmain）。
- 节序对比: 节 ID 与实际位置全部落在依赖图要求的位置，无分叉后果（§1.0→§1.1→§2.1→§2.2→§2.3→§2.4→§2.7）。
- 大纲读者问句: §1.0 四时刻具体是谁→§1.1；§1.1 页表后地址怎么建立→§2.3；§2.1 `_kern_size`/`_end`→§2.3（已声明转交）；§2.2 kinfo 内容→01 篇、换栈→§2.3；§2.3 `_kern_size` 链接来源→本节 `.bss` 引文；§2.4 `p_vaddr` 与 AT() 的桥→本节已给；§2.7 ARM 换栈细节→本轮缺失（见 Findings 的 [P2]）。
- 越界: 无。riscv64 在本质段、§2.7 与三架构行均标「示意」且不展开移植；未把 os/ 锚点或 Ch3/Rust 侧路径命名当本章内容；01 篇交接载荷只作指针（§1.0、§2.2）；失败对照只在 Ch3。
- 结构判定: 主结构成立（Ch1 概念先于 Ch2 C 事实，§2.1→§2.4、§2.2→§2.3 两条依赖边都在使用之前）；局部 P2 两处、P3 一处，见 Findings。
- 回读: §2.4 的掩码式与 §2.1 的 AT() 平移数值对得上（0xF0400000 & 0x07ffffff = 0x00400000），且 unpaged 组与高半组都靠同一条 LOADADDR 掩码落到 `p_paddr`。

SUBAGENT WORK END
