<!-- wf5 {"body_sha": "fedf76030cf770e7722bd8923d322403a6eb04dc7b0937c86fe0e7d68c6cd871", "commit": "d416928139080db4e3f02eb90dc50f532cbbf731", "dispatch": "ses_wf502highebodych142editor815f86abe93b", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r42-02139e9d/artifact/body-ch12-2a076a3c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r42-02139e9d/editor.prompt.md": 1.0}, "role": "editor", "round": "r42", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P3] §2.0 — 路线句把「入口见 §2.4」列在「运行期映射见 §2.3/§2.5」之前，与本章实际小节顺序及后句「先讲 §2.3 再讲 §2.4」不一致 — 按 §2.1→§2.2/§2.2A→§2.3→§2.4→§2.5→§2.7→§2.8 的顺序重写路线句 — 依据: §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- [P3] §2.3 — 「多包一圈」「一整圈」指代映射区间生硬，在 1024 项页目录语境下易被误读为回绕 — 分别改为「多覆盖一段」「从内存上界到 4 GiB 的整段条目」 — 依据: §2.3, outline-ch12:§2.3
- [P3] §2 — 章首句「真值来源」带项目规则术语和直译腔，不是面向读者的通行说法 — 改为「事实依据」或「权威依据」 — 依据: §2, outline-ch12:§Ch2 大纲（C 源码分析）
- [P3] §2.5 — 末段关于 `kmain` 在 `system_init()` 后调用 `add_memmap` 的断言只写反引号路径、未给 `[symbol](path)` 锚点 — 补 `[kmain](minix3/minix/kernel/main.c)` 或 `[add_memmap](minix3/minix/kernel/arch/i386/pg_utils.c)` 锚点 — 依据: §2.5, fact:fact#F1

## Verdicts
- §1 OK — §1, outline-ch12:§Ch1 大纲（理论）, outline-ch12:§本质 / 大纲原则
- §1.0 OK — §1.0, outline-ch12:§1.0, outline-ch12:§构件声明
- §1.1 OK — §1.1, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — §1.2, outline-ch12:§1.0, fact:fact#F2
- §1.3 OK — §1.3, outline-ch12:§Ch1 大纲（理论）, outline-ch12:§Ch3（不在本篇）
- §1.4 OK — §1.4, outline-ch12:§1.2, outline-ch12:§构件声明
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 源码分析）, fact:fact#F1
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — §2.3, outline-ch12:§2.3, fact:fact#F3
- §2.4 OK — §2.4, outline-ch12:§2.4, fact:fact#F2
- §2.5 OK — §2.5, outline-ch12:§2.4, fact:fact#F3
- §2.7 OK — §2.7, outline-ch12:§2.7, outline-ch12:§本质 / 大纲原则
- §2.8 OK — §2.8, outline-ch12:§2.8, fact:fact#F1

## Probes
- 可删句: §2.4 末句「ARM 侧的栈段归属证据见 §2.5，这里不重复。」只是重复指路，删去不影响论证
- 结构判定: Ch1 完成四时刻与 J1–J4 本质建模，Ch2 用必要 C 节选逐项落地，符合章型且讲透
- 构件功能: 大纲声明「失败对照：无」；正文只有局部单句「失败形态」，符合大纲「局部失败形态可作教学反例」
- 中文惯用法: 无禁用词；仅「多包一圈」「一整圈」「真值来源」等措辞问题已列 P3
- 主线详略: 链接、装载、建表、进入、ARM32 对照均围绕 J1–J4 展开，未发现讲得太浅
- 未读懂处: 无；§2.0 路线句次序需回读，已列 P3
- 回读: §2.0 路线句先写入口 §2.4 再写映射 §2.3/§2.5，需回读下一句才理清实际顺序
- 取证腔: §2.5 三处证据表为判定栈落点所必需，未见多余取证腔

SUBAGENT WORK END
