<!-- wf5 {"body_sha": "8ac86fc55c00896fbee29ef60e85bbab0ec53f69cb33ec24f0fdb2278aac1335", "commit": "a353458d26272f130431a260e9b4713607cc32f7", "dispatch": "ses_wf502highebodych306beginn430f2b55d81f", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r06-821c4f46/artifact/body-ch34-5c2c57ec.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r06-821c4f46/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r06", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §3.1 — `LMA`/`VMA` 首次出现（§3.1 首段与「首段 VMA」表行）即直接使用，§3.0 的缩写表未收，初学者不知道这两个缩写的关系。 — 在 §3.0 缩写表加一行「`LMA` / `VMA`：装载地址 / 链接地址」，或在首次出现处写全称。 — 依据: §3.1, outline-ch34:§构件声明
- [P3] §4.1 — 「守卫的原因见 §3.1/§3.5」指错：`AlreadyMapped` 守卫只在 §3.4 解释，§3.1 讲链接形态、§3.5 讲跨距收口。 — 改为「守卫的原因见 §3.4」。 — 依据: §3.4, §4.1
- [P3] §4.2 — 「分工见 §3.2」指错：BSS 清零的分工（装载方清 `[filesz,memsz)`、入口汇编清到 `__bss_end`）在 §3.3，§3.2 只讲解析器。 — 改为「分工见 §3.3」。 — 依据: §3.3, §4.2
- [P3] §4.2 — 「见 §5.1 的装载器测试族与下一段的覆盖边界」里的「下一段」在本节没有覆盖边界可对号，读者落空。 — 改为「见 §5.1 的装载器测试族与末段的覆盖边界」。 — 依据: §4.2
- [P3] §4.5 — 「自引导面不重拷自己的段」在「自引导路径与 v1 路径的分界」段之后又整段出现一次，内容几乎逐字重复。 — 删去后一段，或只把其中唯一的增量「三形态登记见 §3.1」并入前段。 — 依据: §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照

未读懂处: §3.4「去掉 AlreadyMapped 守卫会怎样」一段里 `e3`、`i2`、`pd`、`read_pte_dm`、`ADDR_MASK` 都没有定义，需要 x86 页表结构的前置知识才跟得完推演。

## Verdicts
- §3 OK — §3, §3.0
- §3.0 OK — §3.0, §3.1
- §3.1 OK — §3.1, outline-ch34:§3.1
- §3.2 OK — §3.2, outline-ch34:§3.2
- §3.3 OK — §3.3, outline-ch34:§3.3
- §3.4 OK — §3.4, outline-ch34:§3.4
- §3.5 OK — §3.5, outline-ch34:§3.5
- §3.6 OK — §3.6, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.7 OK — §3.7, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.8 OK — §3.8, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — §失败现场：, outline-ch34:§构件声明
- §4 OK — §4. 实现详解, outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — §4.0, outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — §4.1, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OK — §4.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.3 OK — §4.3, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.4 OK — §4.4, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.5 OK — §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — §4.6, outline-ch34:§4.5/4.6 完整路径与 C 对照

## Probes
- 结构判定: Ch3 的 §3.0–§3.8 加失败现场、小结、术语与 Ch4 的 §4.0–§4.6 齐全，章首段、问题入口与阅读基础都在位，没有缺节或跳节。
- 可删句: §4.5「自引导面不重拷自己的段」一段（与前一节重复）。
- 回读: §3.1 首段与 §3.7「再算一次对齐这笔账」各回读两次。
- 语义同一: §4.4 首句「三份实现做同一件事，指令不同」与 §4.6 小结都把三架构差异归到实现层，语义层同一。

SUBAGENT WORK END
