<!-- wf5 {"body_sha": "910a042027bb42e1d6f0397f5f3b2051d2479efbc9eeec1696357ff296c3fd70", "commit": "5fa5fa4fa56c23e9232ebfda5d99865369df005c", "dispatch": "ses_wf502highebodych121instru3afbc24e375a", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r21-2ae94f45/artifact/body-ch12-ca8c8c72.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r21-2ae94f45/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r21", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
（无）

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.0
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.0, outline-ch12:§2.1
- §1.3 OK — outline-ch12:§1.0
- §1.4 OK — outline-ch12:§1.2, outline-ch12:§1.1
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）, fact:fact#F1
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§2.8
- §2.1 RESOLVED — F-ddc1a8580797 — "`AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)` 只在某段虚拟地址恰好为 0xF0400000 时相等，而本脚本里没有这样的段"
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.2, outline-ch12:§2.3, fact:fact#F1
- §2.3 OK — outline-ch12:§2.4, outline-ch12:§2.3, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F1
- §2.7 OK — outline-ch12:§2.7, outline-ch12:§2.8
- §2.8 OK — outline-ch12:§2.8, outline-ch12:§2.7

## Probes
- 未落地前置: §2.4 页目录/页表两级结构 — §1.0 只给一句分页直觉，完整多级结构被 §1.3 推到 07 篇；§2.4 的 pagedir[1024] 与 4MB 大页在此之前没有落点。
- 结构判定: 节序成立 — Ch1 是模型→不变量→边界→小结；Ch2 是链接→装载→入口→映射→栈→ARM→小结；§2.3 入口先于 §2.4 映射与大纲次序相反，但 §2.0 已说明理由且依赖闭合。
- 引入顺序: 无倒挂 — VMA/LMA（§1.1）→ AT()（§2.1）→ LOADADDR（§2.2）→ objcopy 改名（§2.2A）→ pagedir 五步（§2.4）→ 栈落点（§2.5）。
- 记忆负荷: §2.4 最高 — 三个函数、五个步骤、两张常量表；五步表与 §2.4.1 汇总表把负荷压在可接受范围。
- 回读: §2.1 末段「两段输入对象…」 — 与 AT() 对账不是同一条线，回读到 §2.2A.2 的对象表才接上。

SUBAGENT WORK END
