<!-- wf5 {"body_sha": "eb70677de90354ee234980c6a706e29e5ca41c5be42ce7e5e45fa3b419bd738f", "commit": "893a9edfe354b6ee8d2d767fe78edbf13aac7b57", "dispatch": "ses_wf502highebodych111refereb2b7f0ca3faf", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r11-e2c8d00b/artifact/body-ch12-c96e249f.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r11-e2c8d00b/reference.prompt.md": 1.0}, "role": "reference", "round": "r11", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.3 — ARM 初始栈段归属与 §2.5/§2.6 相反：本节说 `k_initial_stack` 在 `.bss` 定义后切回 `.data`，另两处说等价物在 `.data`。 — 按 §2.5 的表述统一本节这一句。 — 依据: §2.5, §2.6
- [P3] §2.2A — 改名规则段把同一句「`kmain` 的定义由 `kernel/proto.h` 的宏改名（`#ifndef UNPAGED` 下 `#define kmain __k_unpaged_kmain`）」连写了两遍。 — 删掉第二遍。
- [P3] §2.3 — 段末重复「直接症状是停机」：先写「停机而非页错误」，紧接又写「停机，不是页错误」。 — 删掉最后一句。

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, §1.2
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.0
- §1.3 OK — outline-ch12:§1.0
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, fact:fact#F1
- §2.3 OPEN — 依据: §2.5, §2.6
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — outline-ch12:§2.8, fact:fact#F3

## Probes
- 缺数字: §2.3 x86 相对 `call` 的位移只给「0xF0000000 附近」，没给可对照的具体位移或目标地址（正文说可用 nm 复核）。
- 回读: §2.5 的落点结论要回看 §2.4 的五步表与 §2.2A 的改名名单；§2.6 的汇总表再把 §2.1–§2.5 各回读一次。
- 结构判定: 各节都能靠节内表格或结论段查到答案；唯一两节答案不一致的是 §2.3 与 §2.5/§2.6 的 ARM 栈段归属。

SUBAGENT WORK END
