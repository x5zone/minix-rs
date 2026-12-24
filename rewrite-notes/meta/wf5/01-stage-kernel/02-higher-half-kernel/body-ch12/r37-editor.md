<!-- wf5 {"body_sha": "c196eefceb132e2ddc4905cea3ba10997f45e89559725d5f46bfa83eb283d41c", "commit": "9ef679186d3fcc4e80aae296dace5b621fef9701", "dispatch": "ses_wf502highebodych137editor67956a083c44", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r37-31d9c56a/artifact/body-ch12-6ff54d84.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r37-31d9c56a/editor.prompt.md": 1.0}, "role": "editor", "round": "r37", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.2A — 第 181 行相邻两句都以「`head.S` 的 `call _C_LABEL(kmain)`」起头，重复同一主语与同一事实，读起来像改写残留 — 合并为一句，把「`_C_LABEL` 在 ELF 构建下是恒等宏」并进前句，保留「前缀完全由 objcopy 一侧承担」 — 依据: outline-ch12:§2.2
- [P3] §2.2A — 第 227 行「ARM32 一侧是同一形状」措辞生硬，中文技术书通常说「结构相同」 — 改为「ARM32 一侧结构相同」 — 依据: outline-ch12:§2.7

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）, outline-ch12:§构件声明, fact:fact#F1
- §1.0 OK — 依据: outline-ch12:§1.0, outline-ch12:§构件声明
- §1.1 OK — 依据: outline-ch12:§1.1, outline-ch12:§Ch1 大纲（理论）
- §1.2 OK — 依据: outline-ch12:§1.0, outline-ch12:§Ch1 大纲（理论）
- §1.3 OK — 依据: outline-ch12:§1.0, outline-ch12:§Ch3（不在本篇）
- §1.4 OK — 依据: outline-ch12:§1.2, outline-ch12:§构件声明
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, fact:fact#F1
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.2, outline-ch12:§2.3, fact:fact#F1
- §2.3 OK — 依据: outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.4 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — 依据: outline-ch12:§2.7, fact:fact#F2, fact:fact#F3
- §2.8 OK — 依据: outline-ch12:§2.8, fact:fact#F1, fact:fact#F3

## Probes
- 可删句: §2.4 末条「这个函数把 4 GiB 全部置为 PRESENT……」与前文重复，可删去该句或并入上一条，仅保留“上界之下空洞与真实内存没有位级区分”这一层意思。
- 结构判定: Ch1 以四时刻与 J1–J4 建总纲，Ch2 用必要 C 源逐段落到不变量，按章型讲透；无独立失败对照节，仅按大纲教学要点保留局部失败形态。
- 回读: §2.3 的相对位移推导与 §2.4 的建表次序密度最高，但都有结论句与表格支撑，普通技术读者可跟读，无需拆节。
- 中文惯用法: 全文未命中禁用词（腿/接缝/射程/关在低地址）；除 §2.2A「同一形状」外未见明显生造词。
- 构件核对: 大纲 §构件声明 Ch1/Ch2 小结=需要、失败对照=无；正文 §1.4/§2.8 有小结，无独立失败对照节。

SUBAGENT WORK END
