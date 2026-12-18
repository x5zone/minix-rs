<!-- wf5 {"body_sha": "cd80ea3bb0843a3c9bdcf3bbd6c874935d4cc9f43f91c59fdb3019a2eb4068d0", "commit": "a0e1fd30e850033ae10da9f1242b319bf84e273c", "dispatch": "ses_wf502highebodych109editord4fd3841215e", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r09-0202b5d2/artifact/body-ch12-4e7d263f.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r09-0202b5d2/editor.prompt.md": 1.0}, "role": "editor", "round": "r09", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.5 — 合并结论写「前者在后续切根时不再成立」，与上一段「是否移除恒等映射取决于换上的页根」相抵：新页根若保留恒等映射，该前提仍成立。 — 改为「前者在后续切根时可能不再成立（取决于新页根是否保留恒等映射）」。 — 依据: outline-ch12:§2.3, fact:fact#F3
- [P3] §2.2 — 第 1 步把「函数」写进了锚点代码跨度（path:symbol 之后紧跟「 函数」），符号名因此多出一个词。 — 把「函数」移到代码跨度外，只留 path:symbol 锚点。
- [P3] §2.6 — 小结「装载摆放」行的括注重复 §1.1 的定义、多一个空格，并引入全章唯一的英文别名 boot monitor（§2.5 用「引导监视器」）。 — 删去括注与空格，写成「树内自引导路径走 `LOADADDR(p_vaddr)` 的低 27 位」。

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1
- §1.3 OK — outline-ch12:§1.0
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.1, outline-ch12:§2.2
- §2.3 OK — outline-ch12:§2.3, outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OPEN — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — outline-ch12:§2.8
- §1.2 RESOLVED — F-c5410ae17a76 — "按恒等映射→内核高半映射→装根→开分页的次序逐项核对"

## Probes
- 可删句: §1.1 第 2 段「判据列引用 §1.2 的 J1–J4（定义见 §1.2）」与紧随表格的表头「判据（定义见 §1.2）」重复，可删。
- 回读: §2.2A「反方向不等价」一段回读两遍才确定：它说的是前缀不匹配只会得到链接错误或可核对的重定位，不会静默执行低侧副本。
- 结构判定: Ch1 的四时刻模型与 J1–J4 收束完整；Ch2 按链接→装载→入口→映射展开，每段 C 代码都有动机与解码，未滑向参考手册。
- 未读懂处: 无必须求助的段落；§2.3 第 4 条的位移推导与 §2.4 的次序反例密度最高，但逐步可核对。

SUBAGENT WORK END
