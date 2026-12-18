<!-- wf5 {"body_sha": "3d5e4d79739052c88d63cceaba7ebd3767ba3ea350f024bc7b0058238a5c2abc", "commit": "43829b60159c1dbaa01b1be5b34abd97baa3b62b", "dispatch": "ses_wf502highebodych120editor48f2739fe183", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r20-cf4c045e/artifact/body-ch12-4fce422e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r20-cf4c045e/editor.prompt.md": 1.0}, "role": "editor", "round": "r20", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.1 — 第 123 行重复了「`AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)`」一遍（「……这`AT(...)` 与 `AT(...)` 只在……」），句子读不通。 — 删去「这」及其后重复的一遍，保留「`AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)` 只在某段虚拟地址恰好为 0xF0400000 时相等」。 — 依据: outline-ch12:§2.1
- [P3] §2.2A — 2.2A.1 标题「改名规则与段落点」中的「段落点」可读成「段落 + 点」，而本节讲的是对象改名后落到哪个段。 — 标题改为「改名规则与对象落点」。 — 依据: outline-ch12:§2.2
- [P3] §2.2A — 2.2A.2 标题紧贴在上一条列表项之后（标题前缺空行），且只写「名单计数与 mpx.o 落点」，盖不住本节随后讲的两套命名机制与对象落点表。 — 标题前补空行，标题改为「名单计数、mpx.o 落点与两套命名」。 — 依据: outline-ch12:§2.2
- [P3] §2.2A — 两处指代/指路不准确：第 215 行「两套名字对两类读者」里的「读者」实指引用符号的两类对象，第 221 行「（见下条）」之后实际列了三条。 — 「两类引用方」「（见下）」。 — 依据: outline-ch12:§2.2
- [P3] §2.7 — 开头的「（编号按上游大纲：§2.6 留空。）」把 meta 编号带进正文。 — 删去该括注（编号留空无需解释），或把 §2.7/§2.8 重编号为 §2.6/§2.7 并同步交叉引用。 — 依据: outline-ch12:§2.7
- 可删句: §2.1 第 111 行「（`p_filesz` 为段文件字节数，`p_memsz` 为段内存字节数，单位为字节）」中 `p_memsz` 的定义 §1.1 已给，可只留 `p_filesz`。

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）、outline-ch12:§本质 / 大纲原则
- §1.0 OK — 依据: outline-ch12:§1.0
- §1.1 OK — 依据: outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.0
- §1.3 OK — 依据: outline-ch12:§1.0
- §1.4 OK — 依据: outline-ch12:§1.2
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）、fact:fact#F1
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OPEN — 第 123 行重复子句待修。依据: outline-ch12:§2.1
- §2.2 RESOLVED — F-e9970a318c54 — "故 `p_vaddr` 与 `p_paddr` 低 28 位相同"
- §2.2 RESOLVED — F-fff2ea2f333f — "[internalize_phdr](minix3/sys/lib/libsa/loadfile_elf32.c) 按 32/64 位宽度拷贝 `p_vaddr` 与 `p_paddr`。"
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.2、fact:fact#F4
- §2.3 OK — 依据: outline-ch12:§2.4、fact:fact#F2
- §2.4 OK — 依据: outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 依据: outline-ch12:§2.3、fact:fact#F1
- §2.7 OK — 依据: outline-ch12:§2.7、fact:fact#F2
- §2.8 OK — 依据: outline-ch12:§2.8、fact:fact#F1

## Probes
- 结构判定: Ch1 有四时刻与 J1–J4，Ch2 逐段落到 C 源；「小结」两章都有，「失败对照」没有以标题或独立小节出现。
- 深度判定: 每个 C 代码块都有逐段解码与失败形态，主线讲透，没有「结构完整而内容简略」的节。
- 未读懂处: §2.5 的 `bootstrap_start/len` 括注要读者记得 §2.2A 的改名机制，回读一次可解。

SUBAGENT WORK END
