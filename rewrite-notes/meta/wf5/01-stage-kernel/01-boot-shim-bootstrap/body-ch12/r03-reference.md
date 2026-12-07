<!-- wf5 {"body_sha": "eed4d7ab4690de582050e58fd526dc04674d19c7aa71f0c483c9769831a3ef53", "commit": "f13c38da37ac27aa3bdec8d190885e31ed4cf168", "dispatch": "ses_wf501bootbodych103refere21f87a9a14b0", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r03-a150afe8/artifact/body-ch12-05a38195.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r03-a150afe8/reference.prompt.md": 1.0}, "role": "reference", "round": "r03", "rules": "5c1fcd6749d0d48e", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.4 — 自检表逐行缺「回指小节」列，速查时无法从某一行直接跳到原文 — 为每行补回指列（接收对象→§1.1、不变量→§1.2、构造路径→§1.3）

## Verdicts
- §1 OK — §1, §1.0, §1. 概述, outline-ch12:§本质 / 大纲原则
- §1.0 OK — §1.0, outline-ch12:§1.0, fact:fact#非主线
- §1.1 OK — §1.1, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — §1.2, outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — §1.3, outline-ch12:§1.3, fact:fact#F3
- §1.4 OK — §1.4, outline-ch12:§1.4
- §2 OK — §2, §2. C 源码分析, outline-ch12:§Ch2 大纲（C 实现）
- §2.0 OK — §2.0, outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — §2.3, outline-ch12:§2.3

## Probes
- 缺数字: §1.4 — 自检表 11 行无逐行回指小节；接收对象/不变量/构造路径分别对应 §1.1/§1.2/§1.3，读者要读表后散文映射才能定位原文
- 回读: §2.2 — 直跳本节查字段时，需先到 §1.2 确认 I1/I2/I4 的编号语义，才读得懂「对应判据」列
- 速查判定: §2.3 有「出处节」列可直接跳 §2.0/§2.1，§1.4 缺同类列；两张表分工（概念/代码）清楚，未发现无法跳转的断点
- 词面核对: 全篇未出现禁用词（腿/接缝/射程/关在低地址），正文无 F 编号与 meta 引用

SUBAGENT WORK END
