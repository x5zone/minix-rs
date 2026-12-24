<!-- wf5 {"body_sha": "0e691e1ae1cf45ffe1c0bab9f276cb600ca3a6bf858819145cc6b9181de0e994", "commit": "36cd9ee9ced1d51a2e05956ca61ea1af4e26426b", "dispatch": "ses_wf502highebodych135instru07c734661319", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r35-6c98eebf/artifact/body-ch12-0a9bff07.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r35-6c98eebf/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r35", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §1.2 — J2 的核心术语「镜像跨距」首次出现未给定义，读者要到 §2.4 才从 `kern_kernlen`/`_kern_size` 间接推知，§2.5 又改称「映射跨度」 — 在 §1.2 J2 行首次出现处补括注「镜像从基址到 `_end` 的长度」，并把 §2.5 的「映射跨度」统一为「跨距」 — 依据: §1.2, §2.4, §2.5, outline-ch12:§1.0
- [P2] §2.1 — `.usermapped_glo`/`.usermapped` 只列了输入对象，未说明它们是映射给用户态共享的 IPC 入口与内核信息数据段，读者在 §2.3 计算 `kmain` 地址时只能把两段当黑盒 — 在 §2.1 末补一句说明这两段的用途及它们与 `.text` 同属带 `AT()` 的高半段组 — 依据: §2.1, §2.2A 两段式布局：unpaged 段与高半段, §2.3, outline-ch12:§2.1
- [P3] §2.4 — 「为什么用文件级变量而不是参数」的解释落在「两个函数签名不同」这一同义反复上 — 删去该从句，直接陈述「`pg_mapkernel(void)` 不接参数，说明建表所需布局信息来自链接期静态量而非引导器数据」 — 依据: §2.4, outline-ch12:§2.3
- [P3] §2.5 — `tss_init` 与 `system_init()` 两个外部函数名出现时未说明所属章节或作用 — 各补一句短注（如「任务状态段初始化，属 03 篇」「系统初始化之后」）或删去函数名 — 依据: §2.5, §1.3

## Verdicts
- §1 OK — 对照 §1.1、§1.2、§1.3、§1.4、outline-ch12:§Ch1 大纲（理论）、outline-ch12:§构件声明
- §1.0 OK — 对照 outline-ch12:§1.0、§1.1、§2.4
- §1.1 OK — 对照 outline-ch12:§1.1、§1.2、§2.1、§2.2
- §1.2 OPEN — 依据: §1.2, §2.4, §2.5, outline-ch12:§1.0
- §1.3 OK — 对照 outline-ch12:§1.0、outline-ch12:§Ch2 大纲（C 源码分析）、§1.1、§1.2
- §1.4 OK — 对照 outline-ch12:§1.2、§1.1、§1.2
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、outline-ch12:§构件声明、§2.1
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、§2.1、§2.2、§2.2A 两段式布局：unpaged 段与高半段、§2.3、§2.4、§2.5、§2.7、§2.8
- §2.1 OPEN — 依据: §2.1, §2.2A 两段式布局：unpaged 段与高半段, §2.3, outline-ch12:§2.1
- §2.2 OK — 对照 outline-ch12:§2.2、§2.1、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.1、outline-ch12:§2.2、outline-ch12:§2.3、§2.1、§2.5
- §2.3 OK — 对照 outline-ch12:§2.4、outline-ch12:§2.3、§2.2、§2.5、§2.7
- §2.4 OK — 对照 outline-ch12:§2.3、§1.1、§1.2、§2.5
- §2.5 OK — 对照 outline-ch12:§2.3、§1.2、§2.2A 两段式布局：unpaged 段与高半段、§2.4
- §2.7 OK — 对照 outline-ch12:§2.7、outline-ch12:§本质 / 大纲原则、§2.3、§2.2A 两段式布局：unpaged 段与高半段
- §2.8 OK — 对照 outline-ch12:§2.8、outline-ch12:§Ch2 大纲（C 源码分析）、§2.1、§2.2、§2.4、§2.5、§2.7

## Probes
- 未落地前置: §1.1 用 `LOADADDR(p_vaddr)` 指代装载换算，但该宏到 §2.2 才定义；建议把宏名后移或在此补一句换算说明。
- 结构判定: 依赖顺序 §1 概念→§2.1 链接→§2.2 装载→§2.2A 两段布局→§2.3 入口→§2.4/§2.5 映射与栈→§2.7 对照→§2.8 回收成立；§2.3 先于 §2.4 已由 §2.0 说明理由，不需改序。
- 可删句: §2.4.1 末段 vm.h 注释勘误对主线是旁支，但能防读者查表时被误导，建议保留。

SUBAGENT WORK END
