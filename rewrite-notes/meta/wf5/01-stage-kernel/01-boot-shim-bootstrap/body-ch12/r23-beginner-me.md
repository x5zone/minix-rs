<!-- wf5 {"body_sha": "35f5c5701e94ec5ab38b850269a71e1b662d1e805695775a1669365c800f6cc0", "commit": "8d896fe105483eb26bd6fbf8b99dd8883a19d19b", "dispatch": "ses_wf501bootbodych123beginn5bb2a5dbf331", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r23-dbc901e5/artifact/body-ch12-8b82a4e6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r23-dbc901e5/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r23", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.0 — “向上”在讲地址高低的篇章里易被读成更高的地址，且与本章“构造侧/接收侧”的用词不统一 — 改为“向构造侧（引导数据来源）只追到字段来源所需” — 依据: outline-ch12:§1.0
- [P3] §1.3 — “按调用层次走”后列的是先后顺序而非调用层次 — 改为“按调用顺序走” — 依据: outline-ch12:§1.3
- [P3] §2.1 — “i386 用固定的 BOARD_ID_INTEL，不涉及按板名查表的分支”易被读成 i386 的 `kmain` 跳过了名字→板号映射；实际在 i386 上不解析板名的是构造侧 — 补明“i386 的构造侧”，保留 `kmain` 仍统一调用 `get_board_id_by_name` — 依据: fact:fact#F2

## Verdicts
- §1 OK — 依据: outline-ch12:§构件声明, outline-ch12:§本质 / 大纲原则
- §1.0 OK — 依据: outline-ch12:§1.0
- §1.1 OK — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — 依据: outline-ch12:§1.3, fact:fact#F1, fact:fact#F2
- §1.4 OK — 依据: outline-ch12:§1.4
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 实现）
- §2.0 OK — 依据: outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — 依据: outline-ch12:§2.3, fact:fact#F2

## Probes
- 未读懂处: §1.1 第 2 段一次列出 `mbi`/`memmap`/`module_list`/`boot_procs`/`param_buf` 五个字段，第一遍分不清哪些来自引导器、哪些由内核补写；读到 §2.2 的字段表才分开。
- 回读: §1.2 的 I1 判据与 §2.0 的两次 `memcpy` 需要来回对照，才能记住第二次复制的源地址来自第一次复制后的全局 `kinfo`。
- 可删句: 未发现必须删除的句子；§1.0 第二段的机制摘要偏密，但承担后文索引作用。
- 结构判定: §1 概念层与 §2 代码层分工清楚；§1.4、§2.2、§2.3 三张表分别管概念自检、字段映射与代码清单，没有互相替代。
- 术语: “文件作用域”“`.usermapped` 节”章内没有定义，靠 02 篇与 C 语言常识；§1.1 的“同名对象有两个”足以让读者继续。
- 外部知识缺口: §2.1 的 `svc #00` 与 `POORMANS_FAILURE_NOTIFICATION` 只给了一句解释，读者需要知道 ARM 软中断大意；不影响主线。

SUBAGENT WORK END
