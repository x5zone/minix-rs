<!-- wf5 {"body_sha": "580eead95fc25df70a1b7bfe64ec5a40a9cec6624b6bfcd559183723e5383406", "commit": "f8de10c5bd382f6f3594d218a452dedbe9880a9c", "dispatch": "ses_wf502highebodych128beginnda36c58e82df", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r28-108e4a84/artifact/body-ch12-cc83de2c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r28-108e4a84/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r28", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.4 — 第 412 行把“先恒等后高半”反序的后果压成“高半基址被解释为物理地址之差 `_kern_offset = 0xF0000000` 之外的位置”，读者推不出高半基址最终落到哪个物理地址、为何取指读不到内核字节，“因此”没有着落 — 最小修法：改为“若倒过来，恒等映射会覆盖 961 号及之后的条目：高半基址 `0xF0400000` 会被解释成物理地址 `0xF0400000`（比内核实际所在的 `0x00400000` 多出 `_kern_offset = 0xF0000000`），取指读到的不是内核字节。” — 依据: outline-ch12:§2.3, fact:fact#F3
- [P2] §2.5 — 第 546 行结论直接使用 `bootstrap_start`/`bootstrap_len` 与 `add_memmap`，全文未交代这两个字段是什么、谁在何时把引导区间交回空闲链，初学者不知道“不在该区间内、不会被交回空闲内存”为何是判据 — 最小修法：在“不会被 `add_memmap` 交回空闲内存”后补一句：“（`bootstrap_start`/`bootstrap_len` 是引导阶段占用的物理区间，`kmain` 在 `system_init()` 后调用 `add_memmap(&kinfo, kinfo.bootstrap_start, kinfo.bootstrap_len)` 把它交回空闲链，见 `kernel/main.c`）” — 依据: outline-ch12:§2.3, fact:fact#F3
- [P3] §2.3 — 第 247 行先用 `load_stack_start` 而到本节末才说明 `load_stack` 是 4096 字节低半临时栈；第 258 行“执行视图”未定义，读者要猜所指 — 最小修法：247 处加“（`load_stack` 见本节末）”，258 处改成“对‘当前执行地址是否等于链接地址’的依赖不同”或首次出现时给一句定义 — 依据: outline-ch12:§2.3, fact:fact#F2
- [P3] §1.1 — “经 `LOADADDR(p_vaddr)` 掩出 LMA”的“掩出”是自造压缩，读者会读成“掩掉”，且此处还没出现掩码定义 — 最小修法：改为“经 `LOADADDR(p_vaddr)` 取掩码后的值作为 LMA（x86 上等于 `p_paddr`，见 §2.2）” — 依据: §1.1, outline-ch12:§1.1
- [P3] §2.8 — “把 `vm_enable_paging` 提前会取指/压栈落空”的“落空”含义不明（是页错误还是停机），也没限定提前到哪一步之前 — 最小修法：改为“把 `vm_enable_paging` 提前到建表与装载页目录之前会立即页错误（§2.4）” — 依据: outline-ch12:§2.8, fact:fact#F3

## Verdicts
- §1 OK — 对照: outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.0, fact:fact#F1
- §1.2 OK — 对照: §1.0, outline-ch12:§1.0, fact:fact#F1, fact:fact#F3
- §1.3 OK — 对照: outline-ch12:§1.0, outline-ch12:§本质 / 大纲原则
- §1.4 OK — 对照: outline-ch12:§1.2, outline-ch12:§构件声明
- §2 OK — 对照: outline-ch12:§Ch2 大纲（C 源码分析）, fact:pre
- §2.0 OK — 对照: outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.1
- §2.1 OK — 对照: outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 对照: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照: outline-ch12:§2.1, outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — 对照: outline-ch12:§2.3, fact:fact#F2
- §2.4 OPEN — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.5 OPEN — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — 对照: outline-ch12:§2.7, fact:fact#F2
- §2.8 OK — 对照: outline-ch12:§2.8, fact:fact#F1, fact:fact#F3
- §1.0 RESOLVED — F-008a00336761 — "页目录：存放页表项或大页项的表，建表代码修改它；页错误：CPU 访问无映射或权限不符的地址时触发的异常"
- §1.1 RESOLVED — F-b04e9a7a815e — "装载器以 `p_vaddr` 为读入参数经 `LOADADDR(p_vaddr)` 掩出 LMA（x86 上等于 `p_paddr`，见 §2.2）"

## Probes
- 未读懂处: §2.4 第 412 行“高半基址被解释为物理地址之差 `_kern_offset` 之外的位置”，读不出最终映射到的物理地址。
- 未读懂处: §2.5 第 546 行 `bootstrap_start`/`bootstrap_len` 与 `add_memmap` 没有上下文，读到“不会被交回空闲内存”时不知道为何这是判据。
- 回读: §2.3 的相对位移公式要对照 §2.1 的链接布局与本节表格再读一次才顺。
- 可删句: §2.1 末段 `minix_ipcvecs_*` 来源清单与“两段非空”的证据关系没点明，建议加半句衔接。
- 结构判定: 四时刻模型（§1.1）→ J1–J4（§1.2）→ C 落点（§2）顺序成立，§2.6 跳号在 §2.0/§2.7 有交代。

SUBAGENT WORK END
