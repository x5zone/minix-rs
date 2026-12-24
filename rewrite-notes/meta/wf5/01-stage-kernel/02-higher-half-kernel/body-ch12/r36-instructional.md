<!-- wf5 {"body_sha": "5fec379492dc763bf4aace0d1536223db96510c4f288b3609b2bb1595519a083", "commit": "d6eb97159d6bc660a45bb97d0a789f6c4d1ac5b2", "dispatch": "ses_wf502highebodych136instru61ae1f67092b", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r36-7c19a288/artifact/body-ch12-0dd5a0d2.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r36-7c19a288/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r36", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.5 — 镜像跨距的术语统一未完成：本节仍用「映射跨度」指镜像跨距，与 §1.2/§2.4 的「镜像跨距」不一致（F-b0be01bb7cc2 的最小修法只改了本节后一处） — 将「`pg_mapkernel` 的映射跨度按 4MB 向上取整」中的「映射跨度」改为「镜像跨距」 — 依据: §1.2, §2.4, outline-ch12:§2.3

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）, outline-ch12:§构件声明
- §1.0 OK — 依据: outline-ch12:§1.0, outline-ch12:§1.1
- §1.1 OK — 依据: outline-ch12:§1.1, fact:fact#F1, fact:fact#F2
- §1.2 OPEN — F-b0be01bb7cc2 — §1.2 已补「镜像跨距」定义，但 §2.5 仍写「映射跨度」，最小修法未完全落地
- §1.3 OK — 依据: outline-ch12:§1.0, outline-ch12:§Ch3（不在本篇）
- §1.4 OK — 依据: outline-ch12:§1.2, outline-ch12:§构件声明
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§构件声明
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, §2.1, §2.8
- §2.1 RESOLVED — F-be7486ee9b8c — "`.usermapped_glo` 与 `.usermapped` 是映射给用户态共享的区间：前者放 IPC 入口函数，后者放内核信息等共享数据。"
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: outline-ch12:§2.1, outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — 依据: outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.4 OK — 依据: outline-ch12:§2.3, fact:fact#F1, fact:fact#F3
- §2.5 OPEN — 依据: §1.2, §2.4, outline-ch12:§2.3
- §2.7 OK — 依据: outline-ch12:§2.7
- §2.8 OK — 依据: outline-ch12:§2.8

## Probes
- 未落地前置: §2.3 把「pre_init 的五步建表」当作进入高半的前提，但五步要到 §2.4 才展开，读者需按前向指路接受这一前提。
- 概念依赖: §1.1 定义 VMA/LMA 与四时刻 → §1.2 给出 J1–J4 → §2.1 双地址与 AT() → §2.2 LOADADDR → §2.2A 改名与对象落点 → §2.3 入口与换栈 → §2.4 建表五步 → §2.5 栈落点 → §2.7 ARM32 对照，主线依赖闭合。
- 章末掌握物: §1.4 回收四时刻、J1–J4 与符号值/可访问性区分；§2.8 给出 J1–J4 到各节的 C 落点、ARM 差异与交给 Ch3 的 C 事实，符合大纲学会目标。
- 工作记忆: §2.3 的 call 位移推导与 §2.4 的 CR0/CR4 位表密度较高，但均有分步解码和表格支撑，未发现未定义的核心新概念。
- 节序建议: 正文按「链接→装载→入口→映射」展开而大纲写「链接→装载→映射→入口」；§2.0 已说明入口提前的理由，§2.3 也有前向指路，若再版可评估把 §2.4 前移以减少回指。
- 三架构点题: §2.2A.3 以「同一形状、分组原则相同」点明共同语义，§2.3 说「分工相同」，§2.7 明写「两架构语义同一」，§2.8 说「两边语义相同」。

SUBAGENT WORK END
