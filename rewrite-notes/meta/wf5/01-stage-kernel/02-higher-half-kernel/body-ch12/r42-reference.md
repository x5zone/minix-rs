<!-- wf5 {"body_sha": "cd8ed871e0d8744ea8042f50173cb5dfa835d44f1a0024c627636c08d050fe31", "commit": "d416928139080db4e3f02eb90dc50f532cbbf731", "dispatch": "ses_wf502highebodych142refere8c761374f385", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r42-02139e9d/artifact/body-ch12-2a076a3c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r42-02139e9d/reference.prompt.md": 1.0}, "role": "reference", "round": "r42", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P3] §2.1 — 表中“反例，见本节末”指向不精确，`AT(_kern_phys_base)` 反例位于本节中后段，其后还有 `.usermapped` 输入说明一段 — 把“见本节末”改为“见下文 `AT(_kern_phys_base)` 对比段” — 依据: §2.1, outline-ch12:§2.1

## Verdicts
- §1 OK — 对照 §1.1、§1.2、outline-ch12:§构件声明、fact:fact#F1
- §1.0 OK — 对照 §1.1、§1.2、outline-ch12:§1.0
- §1.1 OK — 对照 §1.2、outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 §1.1、§2.3、§2.5、outline-ch12:§1.0
- §1.3 OK — 对照 §1.4、outline-ch12:§1.0、fact:fact#F3
- §1.4 OK — 对照 §1.1、§1.2、outline-ch12:§1.2
- §2 OK — 对照 §1.1、§2.0、outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照 §2.1、§2.7、§2.8、outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 §2.2、§2.2A、outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 §2.1、§2.2A、outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 §2.1、§2.5、outline-ch12:§2.1、fact:fact#F1
- §2.3 OK — 对照 §1.2、§2.2A、outline-ch12:§2.3、fact:fact#F3
- §2.4 OK — 对照 §1.2、§2.5、outline-ch12:§2.4、fact:fact#F2
- §2.5 OK — 对照 §2.1、§2.2A、outline-ch12:§2.1、fact:fact#F1
- §2.7 OK — 对照 §2.2A、§2.4、§2.5、outline-ch12:§2.7
- §2.8 OK — 对照 §2.1、§2.3、§2.4、§2.7、outline-ch12:§2.8

## Probes
- 缺数字: §2.3 — pg_mapkernel 返回的第一个空闲 pde 下标数值未直接给出（961 加按 4MB 向上取整的页数），查值须自行代入 kern_kernlen 计算。
- 缺数字: §2.2A.2 — 三个库清单各自的对象数未列出（只给合计 27），核对单个清单须回 Makefile.inc。
- 回读: §2.1–§2.5 提到 J1–J4 时只写编号，回查定义需跳回 §1.2；§2.8 末尾的 J1–J4 索引可一步到位。
- 结构判定: 各节开头有路线或指针，§2.6 缺号已在 §2.0 说明，章内 §1.x/§2.x 交叉引用目标全部存在。

SUBAGENT WORK END
