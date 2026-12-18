<!-- wf5 {"body_sha": "0ac1e32c136668bf30aa8bacf76e0d97a8605f1c1ec3f8cb4658fade69b0d510", "commit": "19fd8154321a16084e65feb109b126acbbb8f044", "dispatch": "ses_wf502highebodych117editorb36c1144543d", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r17-75fd2327/artifact/body-ch12-12d330f9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r17-75fd2327/editor.prompt.md": 1.0}, "role": "editor", "round": "r17", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.1 — 两段超载：0xF0400000 相等性推导是一句嵌两层括注的长句，「把五处 AT() 都写成 AT(_kern_phys_base)」反事实的主句又被 .bss/NOBITS 括注打断。 — 相等性推导拆成三句（低半三段非空 → 加偏移后已大于基址 → usermapped 两段再推高）；NOBITS 括注移到「后写覆盖先写」的后果之后单独成句。 — 依据: §2.1, outline-ch12:§2.1
- [P3] §1.1 — 四时刻表「进入」行的判据只写「取指与数据都已访问」，漏了 J3 定义里的栈。 — 改成「取指、栈与数据都已可访问（J3）」。
- [P3] §2.2A 两段式布局：unpaged 段与高半段 — 「条目段多收一个 .startup 段」里的「条目段」不是通行说法，读者会误读成表格条目。 — 改成「入口段（ARM 的入口标签所在段）」。
- [P3] §2.4 — 小节标题「建表五步与位表」的「位表」是临时生造词。 — 改成「建表五步与位/常量表」。
- [P3] §2.4 — 正文用「锚点」称呼源码引用，属于 review 工具术语。 — 改成「（`kern_size`、`_end` 两个符号见 `kernel.lds`）」，保留路径即可。

## Verdicts
- §1 OK — §1, outline-ch12:§本质 / 大纲原则
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1
- §1.2 OK — §1.2, outline-ch12:§1.0
- §1.3 OK — §1.3, outline-ch12:§1.0
- §1.4 OK — §1.4, outline-ch12:§1.2
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OPEN — 依据: §2.1, outline-ch12:§2.1
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — §2.3, outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — §2.5, outline-ch12:§2.3, fact:fact#F1
- §2.7 OK — §2.7, outline-ch12:§2.7
- §2.8 OK — §2.8, outline-ch12:§2.8

## Probes
- 可删句: §2.1「两段输入对象……」整段可移到 §2.2A：AT() 对账与两个反例之间的主线不需要 .usermapped 的对象来源。
- 结构判定: Ch1 以四时刻与 J1–J4 完成本质建模；Ch2 按链接/装载/映射/入口逐项落 C 源，符合本章角色，无讲透缺口。

SUBAGENT WORK END
