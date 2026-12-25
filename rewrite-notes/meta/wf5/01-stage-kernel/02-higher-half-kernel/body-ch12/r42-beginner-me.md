<!-- wf5 {"body_sha": "fef561675ca30929f0d8f32624a0412d910cd3b7d11a42daa9ec9c29714abe7a", "commit": "d416928139080db4e3f02eb90dc50f532cbbf731", "dispatch": "ses_wf502highebodych142beginne60d5c3f4237", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r42-02139e9d/artifact/body-ch12-2a076a3c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r42-02139e9d/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r42", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P3] §2.0 — 导读首句称“按 C 源码的实际小节顺序展开”，紧接的清单却把入口 §2.4 列在运行期映射 §2.3/§2.5 之前，与下一句“先 §2.3 再 §2.4”不一致，初学者会误判阅读顺序 — 最小修法：把清单按小节号重排为 §2.1→§2.2/§2.2A→§2.3→§2.4→§2.5→§2.7→§2.8 — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, §2.0

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、outline-ch12:§1.0、outline-ch12:§1.1
- §1.0 OK — 对照 outline-ch12:§1.0、outline-ch12:§1.1
- §1.1 OK — 对照 outline-ch12:§1.1、outline-ch12:§2.1、outline-ch12:§2.2、outline-ch12:§2.3、outline-ch12:§2.4
- §1.2 OK — 对照 outline-ch12:§1.0、outline-ch12:§2.1、outline-ch12:§2.3、outline-ch12:§2.4
- §1.3 OK — 对照 outline-ch12:§1.0、outline-ch12:§Ch3（不在本篇）
- §1.4 OK — 对照 outline-ch12:§1.2
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、fact:fact#F1、fact:fact#F4
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.1、outline-ch12:§2.2
- §2.3 OK — 对照 outline-ch12:§2.3、fact:fact#F1、fact:fact#F3
- §2.4 OK — 对照 outline-ch12:§2.4、fact:fact#F2、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.4、fact:fact#F1
- §2.7 OK — 对照 outline-ch12:§2.7
- §2.8 OK — 对照 outline-ch12:§2.8、fact:fact#F1、fact:fact#F2、fact:fact#F3、fact:fact#F4

## Probes
- 未读懂处: §2.4 的 `call` 位移推导（0xF0000000 附近加括号内小量）需对照 §2.1 的段次序回读一次才顺，正文已给足步骤，最终能跟读。
- 可删句: 未发现必须删除的整句；§2.5 关于 0x526F 魔术字的旁注已明确标注“另一个话题”，起区分 text/data 位置的作用。
- 回读: §2.3.1 的 `I386_VM_GLOBAL` 行把 G 位指向“正文 pgeok 与 G 位的说明”，而正文只说“带 G 位的页表项”，需回看该表才把 0x100 与 G 位对上。
- 结构判定: Ch1 四时刻→J1–J4→范围→小结，Ch2 链接→装载→映射→进入→栈落点→ARM32 对照→小结，与 outline-ch12 的 Ch1/Ch2 大纲逐条对应，理解路径无断裂。

SUBAGENT WORK END
