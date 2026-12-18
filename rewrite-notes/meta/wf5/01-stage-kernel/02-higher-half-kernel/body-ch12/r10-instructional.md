<!-- wf5 {"body_sha": "c37cd4d6edfecaafb0161ed29ab7a7b2d7e9c1d710e291b8d59337171e400a03", "commit": "94a25d642477a560f5cb351490d9ac46e5d3da47", "dispatch": "ses_wf502highebodych110instru52bb5c51f5cf", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r10-94c6c984/artifact/body-ch12-37bf0eb3.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r10-94c6c984/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r10", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.1 — “全文统一”与正文不符：全文交替使用「低侧/高侧」与「低半/高半」两套同义词（§2.1、§2.2A、§2.5、§2.6 均混用）。 — 最小修法：正文统一用一对（建议「低半/高半」），另一对只在 §1.1 注明同义；或把“全文统一”改成“文中交替使用”。 — 依据: §1.1, §1.0
- [P3] §1.2 — J3 的核对次序里「装根」没有定义，Ch1 读者要到 §2.4 的 `pg_load` 才知道它是把页目录基址写进 `CR3`。 — 最小修法：首次出现写成「装根（把页目录基址写进 `CR3`）」，或改用「装载页目录」。 — 依据: §1.2, §1.1
- [P3] §2.2A — 讲前缀闭合的那段把三条机制压进一条长句：objcopy 给全部符号加前缀、`kmain` 的定义由 `proto.h` 宏改名、`_C_LABEL` 在 ELF 下恒等。 — 最小修法：拆成三句或三条短列表，每条只讲一个改名来源。 — 依据: §2.2A, §2.2
- [P3] §2.3 — “两条路径殊途同归，都停在 0xF04xxxxx 一侧”在 §2.5 证明 `k_initial_stktop` 落点之前就下了结论，括注“是否在同一侧的判据见 §2.5”与前半句自相矛盾。 — 最小修法：改为“`call` 的目标在高半；`mov` 写入的栈顶是否也在高半，见 §2.5”。 — 依据: §2.3, §1.2
- [P3] §2.6 — “成对进入”行写“i386 侧已按 §2.5 证据落地”，但 §2.5 证明的是栈在高半（J2），同节索引行又写 J4 → §2.3。 — 最小修法：改成“i386 侧的栈落点见 §2.5，成对切换见 §2.3；ARM 侧按 §2.3 的同构依据成立”。 — 依据: §2.6, §1.2

## Verdicts
- §1 OK — §1, §1.0
- §1.0 OK — §1.0, §1
- §1.1 RESOLVED — F-935c0e8d63be — "恒等映射是虚拟地址等于物理地址的映射"
- §1.2 OK — §1.2, §1.1
- §1.3 OK — §1.3, outline-ch12:§Ch1 大纲（理论）
- §1.4 OK — §1.4, §1.2
- §2 OK — §2, §2.0
- §2.0 OK — §2.0, §2
- §2.1 OK — §2.1, fact:fact#F1
- §2.2 OK — §2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.2A, §2.1
- §2.3 OK — §2.3, fact:fact#F2
- §2.4 OK — §2.4, fact:fact#F3
- §2.5 OK — §2.5, outline-ch12:§2.3
- §2.6 OK — §2.6, §1.2

## Probes
- 概念依赖: ELF 程序头 → VMA/LMA → `AT()`/`p_paddr` → `LOADADDR` → unpaged 改名 → 入口寻址 → 建表五步 → 栈落点 → 小结
- 未落地前置: §2.4 / “细表按条目记录保留区，粗档按粗粒度区间记录”依赖 01 篇 §2.3 的内存图模型，本篇只给交叉引用
- 结构判定: 无独立失败对照节；Ch1/Ch2 各有小结（§1.4/§2.6），与大纲“需要”一致；正文“会怎样”段属局部失败形态（大纲 Ch3 注允许教学反例）
- 三架构: 本切片是 x86-32/ARM32 两架构对照；§2.2A 开头、§2.3 末、§2.6 都点明同形同语义，riscv64 未出现（大纲称只作示意）
- 工作记忆: §2.4 是峰值（三个函数、五步表、§2.4.1 的位/常量表），靠表与代码块分段；概念都有回收，最晚回收的是 §1.2 的「装根」（§2.4）
- 节序: §2.1→§2.2→§2.2A→§2.3→§2.4→§2.5 的依赖链成立；§2.3 的栈落点问题跨过 §2.4 才在 §2.5 回答（见 §2.3 的 P3）
- 回读: §1.1 四时刻表后的术语段与 §2.2A 的前缀段各回读一次

SUBAGENT WORK END
