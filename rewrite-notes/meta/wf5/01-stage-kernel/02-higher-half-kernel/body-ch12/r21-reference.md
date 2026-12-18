<!-- wf5 {"body_sha": "b614fbd109bae8f9faf350255d7f2d4b78e697833ad3e32bbb789229c3ae34c6", "commit": "5fa5fa4fa56c23e9232ebfda5d99865369df005c", "dispatch": "ses_wf502highebodych121referef932c6c83257", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r21-2ae94f45/artifact/body-ch12-ca8c8c72.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r21-2ae94f45/reference.prompt.md": 1.0}, "role": "reference", "round": "r21", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.2 — J2 行只把栈落点点到 §2.5，「镜像跨距」既未定义也未指向 §2.4 的 `_kern_size` 推导，速查跨距时要先翻 §2.8 索引。 — 最小修法：J2 行补「跨距 = `_kern_size`，落点见 §2.4；栈落点见 §2.5」。 — 依据: outline-ch12:§1.0、fact:fact#F1
- [P3] §2.0 — 导读的小节序列从 §2.5 直接跳到 §2.7，§2.6 不存在且无说明，按编号检索会空跑一次。 — 最小修法：在 §2.0 或 §2.8 补一句「编号沿用上游大纲，无 §2.6」。 — 依据: outline-ch12:§Ch2 大纲（C 源码分析）

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、§1.1、§1.2
- §1.0 OK — 对照 outline-ch12:§1.0、§1.1
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.0、fact:fact#F1
- §1.3 OK — 对照 outline-ch12:§1.0、§1.3
- §1.4 OK — 对照 outline-ch12:§1.2
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、§2.0
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.3 OK — 对照 outline-ch12:§2.3、fact:fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、fact:fact#F1
- §2.7 OK — 对照 outline-ch12:§2.7、fact:fact#F2
- §2.8 OK — 对照 outline-ch12:§2.8、§1.2

## Probes
- 缺数字: §2.3/§2.5 的位移与栈顶只给区间值，正文说要 nm 复核却没给可复制命令。
- 回读: §2.4 需先回看 §1.2 的 J1–J4 与 §2.1 的 `_kern_offset`；§2.5 需回看 §2.2A 的改名规则。
- 跳转测试: 从 §1.2 的 J2 到 §2.5 栈落点一跳可达，到跨距落点 §2.4 需经 §2.8 索引；从 §2.7 找 ARM32 链接脚本差异经 §2.2A 两跳。
- 结构判定: 各节可独立打开，§2.8 提供 J1–J4 索引；未发现需要整节重排的检索断点。

SUBAGENT WORK END
