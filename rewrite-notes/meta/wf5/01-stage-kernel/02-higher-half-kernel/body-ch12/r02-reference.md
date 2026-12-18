<!-- wf5 {"body_sha": "f9052e31a4bd445e11cc0cea2b6a415928c1847859469303f0b7419d5a71ffba", "commit": "78e462fd6121c1c8c78c7639bde6645338479e4e", "dispatch": "ses_wf502highebodych102refere3e6b284aaa2b", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r02-0f7bfef9/artifact/body-ch12-8b13cf57.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r02-0f7bfef9/reference.prompt.md": 1.0}, "role": "reference", "round": "r02", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.3 — 编号列表 1–6 把两段解释性说明编进行号，后文却按汇编行号写「第 4 条」（指 `call`，而列表第 4 项是回溯边界），读者按列表回读会读错项。最小修法：把「第 4 条」改成「第 6 条」或直接写 `call kmain`，并把第 3、4 项并回第 2 项。依据: §2.3
- [P3] §2.6 — 「物理基址取值与改名名单（§2.2）」指向的 §2.2 是装载器分析，改名名单实际在 §2.2A。最小修法：把括注改成（§2.2A）。依据: §2.6, §2.2A
- [P3] §2.4 — 开头一句把同一构成列举两遍：「共八条语句：一条断言、一次收集、五步建表与开启、一条返回：一条断言 + 一条收集调用 + 五步建表/开启 + 一条 `return`」。最小修法：只保留一种列举。依据: §2.4
- [P3] §2.2A — 「`kernel.lds` 第一行的 `_kern_vir_base`」与 §2.1 节选的常量顺序不符（节选里第一条常量是 `_kern_phys_base`）。最小修法：改成「顶部常量里的 `_kern_vir_base`」。依据: §2.2A, §2.1
- [P3] §1.4 — 「### 1.4 小结」紧接上一段，标题前缺空行。最小修法：在标题前补一个空行。依据: §1.4

## Verdicts
- §1 OK — §1, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — §1.2
- §1.3 OK — §1.3
- §1.4 OK — §1.4, outline-ch12:§1.2
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2.0
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 RESOLVED — F-ad61b260f6d7 — "首个数据段（`marks[MARK_DATA] == 0` 时）记录 `marks[MARK_DATA] = LOADADDR(phdr[i].p_vaddr)`"
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.2A, §2.1, outline-ch12:§2.3
- §2.3 OPEN — 依据: §2.3
- §2.4 OK — §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — §2.5, §2.2A, outline-ch12:§2.3
- §2.6 OK — §2.6, outline-ch12:§2.7
- §2.7 OK — §2.7, §2.6

## Probes
- 缺数字: §2.4 `pg_mapkernel` 一节 — 内核映射实际占用的页目录条目数（`ceil(kern_size / 4MB)`）没有给出数字；J2 的「末段收口」只能靠读者自己链接后量 `_kern_size`。
- 结构判定: ARM32 对照分散在 §2.2A、§2.3、§2.5、§2.6 四处，速查时要按 §2.6 的指路跳转；本章没有单独的对照小节。

SUBAGENT WORK END
