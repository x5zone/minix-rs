<!-- wf5 {"body_sha": "d7853b365b7c89f0f67a17c3236df6802c79165107e7bb91dc0d70658d1aef2e", "commit": "638471817921b611f9d4f712f5be08a4ce3bec9d", "dispatch": "ses_wf502highebodych104referef1f005748702", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r04-d3a6f4c8/artifact/body-ch12-020a00ab.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r04-d3a6f4c8/reference.prompt.md": 1.0}, "role": "reference", "round": "r04", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.0 — 「按四时刻顺序」与实际阅读顺序不符：§2.3 入口排在 §2.4/§2.5 映射之前，而 §1.1 与 §2.6 的次序是链接→摆放→映射→进入。 — 把路线句改成实际顺序（先 §2.3 入口调用链，再 §2.4 建表与 §2.5 栈落点），或把 §2.3 移到 §2.5 之后。 — 依据: §1.1、outline-ch12:§Ch2 大纲（C 源码分析）
- [P3] §2.4 — 「细表/粗档差异见 01 篇 §2.4」指向不存在的节：01-boot-shim-bootstrap.md 的 Ch2 只到 §2.3。 — 改指 01 篇现有的节或删掉括注。 — 依据: rewrite-notes/01-stage-kernel/01-boot-shim-bootstrap.md 的节标题（Ch2 止于 §2.3）
- [P3] §2.4 — `CR3` 在 `pg_load` 一步与 PGE 说明里使用，但旁栏只定义了 `CR0`/`CR4`，没有一句说明 `CR3` 是什么。 — 在旁栏首句补「`CR3` 是页目录基址寄存器」，或在首次出现处加半句。 — 依据: §2.4
- [P3] §2.2A — 「head.o/pre_init.o/pg_utils.o 这类对象在普通清单里也有一份（或只以 `unpaged_` 形式入链）」把互斥情况并在一句里，读者查不到某个对象到底有没有普通副本；§2.3 又明确 `pre_init.c` 不在任何 `SRCS` 里。 — 对每个对象写一句确定的话，或删掉括注只保留「判断看符号名」。 — 依据: §2.2A、§2.3

## Verdicts
- §1 OK — 对照 outline-ch12:§1.0、outline-ch12:§1.1、§1.2
- §1.0 OK — 对照 outline-ch12:§1.0
- §1.1 OK — 对照 outline-ch12:§1.1、§1.2
- §1.2 OK — 对照 outline-ch12:§1.0、fact#F1
- §1.3 OK — 对照 outline-ch12:§1.0
- §1.4 OK — 对照 outline-ch12:§1.2
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、fact#F3
- §2.0 OPEN — 依据: §1.1、outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1、fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.1、fact#F1
- §2.3 OK — 对照 outline-ch12:§2.4、fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3、fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact#F3
- §2.6 OK — 对照 outline-ch12:§2.7、outline-ch12:§2.8
- §2.7 OK — 对照 outline-ch12:§2.8

## Probes
- 缺数字: §2.2A ARM 侧映射粒度只写「与 i386 的不同」，未给具体粒度（i386 已给 4MB）。
- 回读: §1.3 末尾「区分方法已经在上文给出」没有节号，读者需回扫 §1.1 末段。
- 可删句: §1.1 首段的「（定义见 §1.2）」与紧随表头的「判据（定义见 §1.2）」重复。

SUBAGENT WORK END
