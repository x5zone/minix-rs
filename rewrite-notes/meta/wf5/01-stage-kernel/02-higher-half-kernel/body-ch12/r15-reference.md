<!-- wf5 {"body_sha": "15394e2551d35e67704e54078cef1d3f84d65f35a0a754e4fc8975afab034997", "commit": "6e19841e1f6bdd84f2e887f2a900fcf0d2d49c89", "dispatch": "ses_wf502highebodych115refere3e087b6d604f", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r15-403b875b/artifact/body-ch12-f9e0075e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r15-403b875b/reference.prompt.md": 1.0}, "role": "reference", "round": "r15", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
（无）

## Verdicts
- §1 OK — §1.0, §1.1, §1.2, §1.3, §1.4
- §1.0 OK — outline-ch12:§1.0, §1.1, §1.2
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1, §1.2
- §1.2 OK — outline-ch12:§1.0, fact:fact#F3, §1.1
- §1.3 OK — outline-ch12:§1.0, §1.4
- §1.4 OK — outline-ch12:§1.2, §1.1, §1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, §2.0, §2.8
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）, §2.1, §2.3, §2.4, §2.5, §2.7
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1, §1.2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4, §2.1
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, fact:fact#F1, §2.5
- §2.3 OK — outline-ch12:§2.4, outline-ch12:§2.7, fact:fact#F2, §1.2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3, §1.2
- §2.5 OK — outline-ch12:§2.3, fact:fact#F1, fact:fact#F3, §2.2A
- §2.7 OK — outline-ch12:§2.7, §2.3, §2.8
- §2.8 OK — outline-ch12:§2.8, §1.2, §2.4, §2.5

## Probes
- 缺数字: §2.4 pg_mapkernel — 「除以 4MB 得下标 961」只给结果，没有 0xF0400000 ÷ 0x400000 的算式，读者要心算才能核对起点。
- 回读: §2.3 末段 ARM 对照句压缩了 §2.2A 的改名规则与 §2.5 的收段证据，跳读时应回读这两节。
- 缺速查: 全章没有「符号 → 输出段 → 地址侧」总表；查 k_initial_stktop、k_boot_stktop、_kern_size、pagedir 要分散翻 §2.4 与 §2.5。
- 结构判定: §2.7 只有入口寄存器与换栈五行；其余 ARM32 差异散在 §2.2A、§2.3、§2.5，直到 §2.8 末段才汇总。
- 术语: 「装根」（§1.2 J3）、「切根/页根」（§2.5）与「装 CR3」（§2.4）指同一动作，检索时统一用 CR3 才能串起来。
- 可删句: §2.4 的 pg_identity「C 行为」末句提前讲了 vm_enable_paging 的清除/重设次序，后文 vm_enable_paging 解码会完整再说一遍。
- 术语: PAE 只在 §2.4 的代码题注出现，正文与 §2.4.1 位表都没有解释或指路。

SUBAGENT WORK END
