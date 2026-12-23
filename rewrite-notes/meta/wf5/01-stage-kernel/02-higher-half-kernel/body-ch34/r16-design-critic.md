<!-- wf5 {"body_sha": "5abd991d89776c8c100a37745725b4d7fe18501e83e2ce29104d494f05527e95", "commit": "e8bf5eac14ea079a2bcff14fd3e4456c073e5d9c", "dispatch": "ses_wf502highebodych316design0230f69be9c1", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r16-cbe3d9d3/artifact/body-ch34-08a0e85d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r16-cbe3d9d3/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r16", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §4.1 — 「后两个地址看起来像高地址，但 bit 38 是 0，符号扩展后落在低半」不成立：`0xFFFFC00000000000`/`0xFFFFFC0000000000` 的高位是 1 而 bit 38 是 0，它们是非法 Sv39 canonical 地址，不是被符号扩展进低半（`riscv64.ld` 头注原文即「NOT valid Sv39 canonical high addresses (VPN[2] = 0)」）。 — 改为「后两个地址不是合法的 Sv39 canonical 地址（bit 38 与高位不一致，VPN[2] = 0）」。 — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- [P3] §3.2 — 「构造这个类型的 `validate` 已经跑过段形检查」与 §4.2 及源码不符：`KernelImage::validate` 只做段间重叠与源/目标重叠两道目标侧检查，段形检查在 `compute_kernel_layout` 的迭代里。 — 改为「构造这个类型前的 `compute_kernel_layout` 迭代已经跑过段形检查（`validate` 只做目标侧重叠检查）」。 — 依据: outline-ch34:§3.2, fact:fact#F4
- [P3] §4.5 — 「两个基址与跨距是常量（…，L9 对账）」把两个基址归给 L9；L9 只对账跨距与 `KERN_SIZE`，基址由宿主测试 `bootface_bases_match_linker_scripts` 对账（§3.1 已如此写）。 — 把「L9 对账」限定为跨距，基址改指 `bootface_bases_match_linker_scripts`。 — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, code:§Ch4. 衔接声明

## Verdicts
- §3 OK — 依据: outline-ch34:§Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单
- §3.0 OK — 依据: outline-ch34:§本质 / 大纲原则, code:§Ch1. 核心抽象
- §3.1 OK — 依据: outline-ch34:§3.1, fact:fact#F1, code:§Ch2. 四条不变量
- §3.2 OK — 依据: outline-ch34:§3.2, fact:fact#F4, code:§Ch3. 决策清单
- §3.3 OK — 依据: outline-ch34:§3.3, fact:fact#F1, code:§Ch2. 四条不变量
- §3.4 OK — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — 依据: outline-ch34:§3.5, fact:fact#F1, code:§Ch2. 四条不变量
- §3.6 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.8 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §失败现场： OK — 依据: outline-ch34:§3.1, outline-ch34:§3.2, fact:fact#F1
- §小结 OK — 依据: outline-ch34:§构件声明, outline-ch34:§Ch3 大纲（Rust 设计决策）
- §术语 OK — 依据: outline-ch34:§构件声明
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.0 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.1 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1
- §4.2 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.4 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.5 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F3
- §4.6 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F2, fact:fact#F3
- §小结 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）
- §术语 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）

## Probes
- 结构判定: Ch3 按设计决策分节、Ch4 按实现顺序分节，两章角色与大纲的章级判据一致。
- 契约核对: M-1–M-11 在 §3、§4 都有对应落点；未发现把被 C 行为否决的方案写成「保留」。
- 三架构对照: 建根（Step 2b/2c）与跳转（call / ldr / la+delta）的差异都归在同一语义下叙述，两条 [ARCH] 在文档、设计与代码三处一致。
- 未读懂处: §3.4「现行注释按 `map_huge` 的错误集陈述」这句括注指代不清，未据此判 finding。

SUBAGENT WORK END
