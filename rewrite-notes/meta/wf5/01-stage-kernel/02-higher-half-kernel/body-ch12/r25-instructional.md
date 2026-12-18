<!-- wf5 {"body_sha": "7ffb133d149b6a34922f2f5a839bc4c6cf2e06f06aa63706f378deef993b8ce3", "commit": "dd642d0c81eab9ac2fcd5ecdde93082f2662b38f", "dispatch": "ses_wf502highebodych125instru09c6aff57957", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r25-11b0519c/artifact/body-ch12-a8064086.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r25-11b0519c/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r25", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.1 — 四时刻表的「映射」行列出「设备窗口（设备寄存器或空洞区间）」，但全章再没有用这个名字展开；§2.4 讲同一对象时称「不是 DRAM、而是设备寄存器或空洞的区间」并用 PWT/PCD 处理。 — 删去「设备窗口」括注，或统一改名为「设备/空洞区间」并在 §2.4 首次出现处回指。 — 依据: outline-ch12:§1.1
- [P3] §2.3 — 末段讲 ARM 的 `k_initial_stack` 落在 `.data`（改名名单、`kernel.lds` 收段），这是 §2.5 证据表的内容，却提前出现在入口一节，并与 §2.5、§2.7、§2.8 三处重复。 — 把该段移到 §2.5 的证据表之后（或 §2.7），§2.3 只留一句「ARM 侧同理，见 §2.5」。 — 依据: outline-ch12:§2.3, outline-ch12:§2.7
未落地前置: §2.2 用 `p_paddr < 0x08000000` 说明 27 位掩码不丢信息，但这个上界没有在正文里由 `_kern_phys_base = 0x00400000` 与镜像大小推出，读者只能先接受。

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, outline-ch12:§本质 / 大纲原则
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1, fact:pre
- §1.2 OK — outline-ch12:§1.0
- §1.3 OK — outline-ch12:§Ch1 大纲（理论）, fact:pre
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — outline-ch12:§2.7
- §2.8 OK — outline-ch12:§2.8

## Probes
- 新概念依赖: ELF 程序头 → PT_LOAD、VMA/LMA → AT()/LMA 平移 → LOADADDR → unpaged/高半分组 → __k_unpaged_ 符号前缀 → 恒等映射/高半映射 → PSE/PG → 换栈/跳转 → J1–J4 回收。
- 章末掌握物: §1.4 回收四时刻、J1–J4 与符号值/可访问性；§2.8 按四时刻表回收 C 产物并给 J1–J4 的 C 源落点索引。
- 回读: §1.1 的判据列用了 §1.2 才定义的名字，但每行已带一句判据，回读成本低；不建议为此调换节序。
- 结构判定: §2.3 先于 §2.4/§2.5 是倒序，§2.0 已声明理由（先控制流后机制），可接受；§2.3 末段的 ARM 栈是唯一错位（见 Findings 的 P3）。
- 三架构: §2.2A.3 以「同一形状／分组原则相同」、§2.7 以「两架构语义同一……实现差异见下表」点明共同语义；riscv64 按大纲只作示意，正文未提。
- 失败形态: Ch2 构件声明「失败对照：无」，正文的「……会怎样」都是单机制局部反例（含 §2.2A.4），未见独立的失败对照结构。

SUBAGENT WORK END
