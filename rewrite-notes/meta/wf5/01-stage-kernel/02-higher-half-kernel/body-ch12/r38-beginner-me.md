<!-- wf5 {"body_sha": "5b7696072888beae72a6066d88c6ff5e969a39fdffee4d40f3f9cb0357110c3c", "commit": "6d5e9b2d9bc8f69385660c5a2d2bf3f9abf89d94", "dispatch": "ses_wf502highebodych138beginn16ff2adc60da", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r38-3e2c11d8/artifact/body-ch12-f3f74654.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r38-3e2c11d8/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r38", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — `pre_init.c` 自行定义 `UNPAGED` 的分句称要取得未改名的 `kmain` 原型，紧接着又说它不引用 `kmain`，读者会追问这个定义的作用 — 删去该分句，或补一句说明源码注释如此而实际不改变 `head.S` 与 `main.c` 的符号匹配 — 依据: outline-ch12:§2.3

## Verdicts
- §1 OK — §1.0, outline-ch12:§1.0, outline-ch12:§本质 / 大纲原则
- §1.0 OK — §1.1, §2.4, outline-ch12:§1.0
- §1.1 OK — §1.2, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — §1.1, §2.3, §2.4, §2.5, outline-ch12:§1.0
- §1.3 OK — §1.1, outline-ch12:§1.0, outline-ch12:§Ch3（不在本篇）
- §1.4 OK — §1.1, §1.2, outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§构件声明
- §2.0 OK — §1.1, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.3, fact:fact#F1
- §2.3 OK — outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F1
- §2.7 OK — outline-ch12:§2.7, outline-ch12:§本质 / 大纲原则, §2.8
- §2.8 OK — outline-ch12:§2.8, outline-ch12:§Ch2 大纲（C 源码分析）, §2.7

## Probes
- 未读懂处: §2.3 的 call 位移推导（`S − (P + 5)` 与括号内小量）步骤齐全，但初学者需要回读才能把位移的位模式回绕与“低半取指、跳到高半”连起来。
- 未读懂处: §2.4 第 5 步表先出现 `CR0.PG`/`CR0.WP`/`CR4.PSE`/`CR4.PGE`，四个位的含义到同节后文和 §2.4.1 才展开。
- 外部知识缺口: §1.3 范围表里的 GDT/TSS/IDT、VBAR、stvec 未在 Ch1–Ch2 解释；作为后续篇目的边界索引可接受，但初学者会停顿。
- 回读: §1.2 J2 的“末段 `paddr + memsz` − 首段 `paddr`”需要回看 §1.1 四时刻表的装载行才容易对上。
- 结构判定: Ch1 先给四时刻与 J1–J4，Ch2 在 §2.0 交代“入口先于映射”的讲解次序，初学者从总纲到源码的路径连续。
- 讲透判定: 主线 ML-1、ML-2、ML-3 在 §1.1、§2.1–§2.5 均有对应 C 落点，未发现“讲得太浅”的问题。
- 术语: 恒等映射、高半、VMA/LMA、PT_LOAD 在 §1.1 首次定义，后文沿用一致，没有同概念换名。
- 复核: 对照 outline-ch12 与 fact F1–F4，本章的链接、装载、映射、进入四条线均有落点与锚点。

SUBAGENT WORK END
