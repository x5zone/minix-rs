<!-- wf5 {"body_sha": "4292c9f9dea132899a66089f6c0d6091af010f8dffd593e605c6bead2c74b141", "commit": "19fd8154321a16084e65feb109b126acbbb8f044", "dispatch": "ses_wf502highebodych117beginn2a29feb75b3f", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r17-75fd2327/artifact/body-ch12-12d330f9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r17-75fd2327/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r17", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.1 — 第 123 行一句里叠了三层括注和四个前提（低半三段非零、加偏移后已过 0xF0400000、usermapped 两段再抬升、.text 严格大于基址），要回读才能拆开。最小修法：拆成三条短句或子弹，按前提顺序排列。依据: outline-ch12:§2.1
- [P3] §2.3 — 位移公式 `0xF0400000 + 低半总长 + usermapped 两段跨度 + …` 没有标注它忽略了 §2.1 刚强调过的 4KiB 对齐填充，读者拿 `nm` 对照会对不上。最小修法：公式后补一句「该式忽略对齐填充，精确值以 nm 为准」。依据: outline-ch12:§2.4
- [P3] §2.3 — 「回溯器」与「VM 服务」都是首次出现即当已知词使用，初学者只能靠猜。最小修法：前者首次出现处补一句「沿帧指针链回溯调用栈的工具」，后者改成「内核主流程（后续的 VM 初始化）」。依据: outline-ch12:§2.4
- [P3] §2.5 — 末尾结论段一句里同时塞了 J2、_kern_size、_end、4MB 取整、「不缺页」五个断言与三个括注。最小修法：先单独给结论句，再把「名字带 __k_unpaged_ 不是判据」拆成下一句。依据: outline-ch12:§2.3

## Verdicts
- §1 OK — §1. 概述, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0, §1.1
- §1.1 OK — outline-ch12:§1.1, §1.2
- §1.2 OK — outline-ch12:§1.0, §1.1
- §1.3 OK — outline-ch12:§1.0
- §1.4 OK — outline-ch12:§1.2
- §2 OK — §2. C 源码分析, outline-ch12:§Ch2 大纲（C 源码分析）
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
- 未读懂处: §2.4 第 373 行「细表按条目记录保留区，粗档按粗粒度区间记录」里的「细表/粗档」是 01 篇的概念，本章没有定义，只能跳过。
- 未读懂处: §2.1 第 131 行「MMIO」未解释，只能按内存映射 I/O 猜。
- 可删句: §2.5 第 522 行关于 `.short 0x526F` 与文件头注释的旁注不服务本节「栈落在哪个段」的判断。
- 回读: §2.1 第 123 行长句读了三遍才拆出三个前提。
- 结构判定: Ch1 是四时刻与 J1–J4 的理论总纲（§1.0–§1.4），Ch2 按链接→装载→入口→运行期映射展开（§2.1–§2.5），§2.7 对照、§2.8 回收，与 outline-ch12 的构件声明一致。

SUBAGENT WORK END
