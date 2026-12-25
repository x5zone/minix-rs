<!-- wf5 {"body_sha": "3aa5cc7c340170b22890875aae64ed2af233399f00c54e4c9da4b91f9cfe0937", "commit": "614e8d6beea6dc2cbf4be2bfea26b43d153d3050", "dispatch": "ses_wf502highebodych151navigad251682c536a", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r51-f76b0d69/artifact/body-ch12-6740759b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r51-f76b0d69/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r51", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P3] §2.5 — §2.4 把「ARM 侧的栈段归属证据」指向 §2.5，但 §2.5 标题与首段只讲 i386 的 `mpx.S`，ARM 结论只出现在证据表第 2 行括注里，跳读时容易错过 — 在 §2.5 首段末补一句该表同时给出 `earm/mpx.S` 的 `.data` 对照，或在表前点明第 2 行含 ARM32 — 依据: outline-ch12:§2.4
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — §2.2A 首段把 §2.2A.2 概括为「对照两套命名机制」，漏了该节先给的改名名单与 27 个对象总数（§2.2 正是把清单出处指到这里） — 把小节导览改为「§2.2A.2 名单与两套命名机制」 — 依据: outline-ch12:§2.2

## Verdicts
- §1 OK — outline-ch12:§1.0, outline-ch12:§1.1
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.0
- §1.3 OK — outline-ch12:§1.0, outline-ch12:§构件声明
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2
- §2.3 OK — outline-ch12:§2.3, fact:fact#F1
- §2.4 OK — outline-ch12:§2.4, fact:fact#F2
- §2.5 OK — outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F1
- §2.7 OK — outline-ch12:§2.7
- §2.8 OK — outline-ch12:§2.8

## Probes
- 跳读点: §2.2A.2 名单与两套命名机制 —— 只看「对象—段—执行侧」落点表即可定位 `mpx.o` 进高半 `.bss`，这是 §2.5 判定的入口。
- 结构判定: 章首段与 §1.0/§2.0 导读可建立四时刻→J1–J4→C 落点地图；节序按四时刻推进，§2.6 空号与 ARM 汇总位置已交代；§2.8 小结回收 J1–J4 并交给 Ch3。
- 回读: 无需回读；§1.1 的符号值与可访问地址区分在 §2.4 换栈与相对 `call` 段直接回收。

SUBAGENT WORK END
