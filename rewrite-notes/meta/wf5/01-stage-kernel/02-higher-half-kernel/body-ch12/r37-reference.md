<!-- wf5 {"body_sha": "e7592945e9c2ca685e084037d37c01fcffb3717c739b414b2b309aea81171f69", "commit": "9ef679186d3fcc4e80aae296dace5b621fef9701", "dispatch": "ses_wf502highebodych137refere530596746264", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r37-31d9c56a/artifact/body-ch12-6ff54d84.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r37-31d9c56a/reference.prompt.md": 1.0}, "role": "reference", "round": "r37", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.2A — §2.2A.2 的“（合计 27 个对象被改名）”紧接在三个库清单之后，容易被读成三个库清单之和而不是全名单合计（9 个显式对象加三个库清单） — 把括注改为“全名单合计 27 个对象被改名”并保留“逐项名单查该文件”的指路 — 依据: §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.2
- [P3] §2.2A — §2.2A.1 连续两句重复“`head.S` 的 `call _C_LABEL(kmain)`”，第二句只需承接 `_C_LABEL` 的宏展开 — 第二句删去重复主语，改为“其中 `_C_LABEL` 在 ELF 构建下是恒等宏（`sys/arch/i386/include/asm.h`），前缀完全由 objcopy 一侧承担。” — 依据: §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.2
- [P3] §1.3 — 归属表的六个文档路径与“下一篇 `03-kmain-cstart.md`”都是行内代码而非链接，按参考手册查相邻章时不能直接跳转 — 把这六处路径改为指向对应文档的 Markdown 链接（相对路径不变） — 依据: §1.3, outline-ch12:§Ch1 大纲（理论）

## Verdicts
- §1 OK — 对照 §1, outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — 对照 §1.0, outline-ch12:§1.0
- §1.1 OK — 对照 §1.1, outline-ch12:§1.1
- §1.2 OK — 对照 §1.2, outline-ch12:§1.2
- §1.3 OK — 对照 §1.3, outline-ch12:§Ch1 大纲（理论）
- §1.4 OK — 对照 §1.4, outline-ch12:§1.2
- §2 OK — 对照 §2, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照 §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 §2.1, fact:fact#F1
- §2.2 OK — 对照 §2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.2, fact:fact#F4
- §2.3 OK — 对照 outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — 对照 outline-ch12:§2.7, §2.7
- §2.8 OK — 对照 outline-ch12:§2.8, fact:fact#F1

## Probes
- 缺数字: §2.2A.2 — 只给出“合计 27 个对象被改名”，章内未列逐项名单，核对单个对象是否进低半需跳 `i386/Makefile.inc`。
- 回读: §2.2A 需回看 §2.1 的 `AT()` 表、§2.5 需回看 §2.2A.2 的 `mpx.o` 判据、§2.4.1 需回看 §2.4 正文，三处均有显式指路，跳转不超过一次。
- 结构判定: 四时刻表、J1–J4 表、对象落点表、位常量表、架构对照表与 §2.8 的 J1–J4 索引齐备，按节名或符号可直接定位。

SUBAGENT WORK END
