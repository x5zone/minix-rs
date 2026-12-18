<!-- wf5 {"body_sha": "7f41b4b43f26b7a3a14bbf442def64347f11b86109aa375c3bb122bc578c1f08", "commit": "78e462fd6121c1c8c78c7639bde6645338479e4e", "dispatch": "ses_wf502highebodych102instru75d8910248c5", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r02-0f7bfef9/artifact/body-ch12-8b13cf57.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r02-0f7bfef9/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r02", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §1.1 — `PT_LOAD` 首次出现即当作已知术语（大纲术语候选要求在 Ch1 引入，真正解释在 §2.2）。最小修法：在 §1.1 表格前的定义句里补「`PT_LOAD` 即可加载段」，或把该格改成「可加载段」。依据: §1.1, outline-ch12:§1.1
- [P2] §2.2 — 一段内连续引入 `marks[MARK_DATA]`、`LOADADDR`、`internalize_phdr`、`offset`、`phdr[i]` 等未铺垫的装载器标识，读者无法建立依赖图。最小修法：拆成「筛选（PT_LOAD、PF_W|PF_X）→ 读入目标（p_vaddr）→ 对账（LOADADDR 与 p_paddr）」三条，`marks` 与 `offset` 各给一句解释。依据: §2.2, outline-ch12:§2.2
- [P2] §2.2A — 首句「前一小节里」现在指 §2.2（ELF 程序头），而 `.unpaged_text`/`.text` 的收段讲的是 §2.1。最小修法：把「前一小节」改成「§2.1」。依据: §2.2A, outline-ch12:§2.2
- [P2] §2.3 — 「逐行解码」列了 6 条而代码只有 4 行，且下文「第 4 条的相对位移」仍指 `call`（现为第 6 条）。最小修法：把第 3/4 条并入第 2 条作附注，或重排编号并把「第 4 条」改成正确编号。依据: §2.3, outline-ch12:§2.4
- [P2] §2.5 — 只结论「落点在高一侧」，未把 J2 的第二半说全：`k_initial_stack` 在 `_kern_size` 覆盖的末段、换栈后不缺页。最小修法：补一句正面结论（栈在 `.bss` 内、`_end` 之前，`kern_kernlen` 按 4MB 向上取整覆盖它）。依据: §2.5, outline-ch12:§2.3
- [P2] §2.7 — 小结只回收 §2.1/§2.3/§2.4，缺 §2.2（ELF 装载）、§2.5（栈落点）与 ARM 对照，也未交给 Ch3。最小修法：补两条对应小结，并加一句「交给 Ch3 设计对照」。依据: §2.7, outline-ch12:§2.8
- [P3] §2.6 — 「改名名单（§2.2）」指向已改名为 §2.2A 的位置。建议改为「§2.2A」。
- [P3] §1.3 — 「L0–L10」未介绍，读者到 §5.2 才知道是什么。建议加半句说明或删掉这个 token。
- [P3] §2.3 — 「入口约定（来自 `head.S` 的 `multiboot_init`） 把」缺主语且多一个空格；「`assert(...)` 失败即断言失败」同义反复。建议改为「`multiboot_init` 把 …」与「魔术值不符即断言失败」。
- [P3] §2.4 — 「共八条语句：…：…」同一枚举连写两遍。建议删去后半句。

## Verdicts
- §1 RESOLVED — F-5f3758342cdb — "本章只给四时刻模型与 J1–J4，不设独立失败对照节"
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OPEN — 依据: §1.1, outline-ch12:§1.1
- §1.1 RESOLVED — F-9693a7cec466 — "这里 VMA 指虚拟地址、LMA 指装载地址（后文沿用这些缩略语）"
- §1.2 RESOLVED — F-f2c02e3f846c — "入口 SP/PC 成对切换、不返回"
- §1.3 OK — §1.3, outline-ch12:§1.1
- §1.4 OK — §1.4, outline-ch12:§1.2
- §2 RESOLVED — F-3413822af29f — "局部失败形态随各节讲，不设独立失败对照节"
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, outline-ch12:§2.1
- §2.2 OPEN — 依据: §2.2, outline-ch12:§2.2
- §2.2 RESOLVED — F-c161f2d6e26c — "这就是与 §2.1 `AT()` 对账的桥（J1 的装载侧落点）"
- §2.2A 两段式布局：unpaged 段与高半段 OPEN — 依据: §2.2A, outline-ch12:§2.2
- §2.3 OPEN — 依据: §2.3, outline-ch12:§2.4
- §2.3 RESOLVED — F-d0f98e751e3f — "把 `%ebx`（`multiboot_info` 指针）与 `%eax`（`MULTIBOOT_INFO_MAGIC` = `0x2BADB002`）压栈后 `call pre_init`"
- §2.4 OK — §2.4, outline-ch12:§2.3
- §2.5 OPEN — 依据: §2.5, outline-ch12:§2.3
- §2.6 OK — §2.6, outline-ch12:§2.8
- §2.7 OPEN — 依据: §2.7, outline-ch12:§2.8

## Probes
- 未落地前置: §2.2A 的 `pde`（页目录下标）到 §2.4 才解释，代码摘录先用。
- 可删句: §2.3 代码块前「ARM32 侧 `head.S` 以 `r0`/`r1` 传入 `pre_init`…」与本节开头的入口约定重复。
- 结构判定: 节序按链接→装载→布局→运行期映射→入口→栈→归纳→小结推进，依赖方向成立；建议保持，只修 §2.2A 的「前一小节」。
- 回读: §2.4 的位与常量集中在 §2.4.1，回读成本可控。

SUBAGENT WORK END
