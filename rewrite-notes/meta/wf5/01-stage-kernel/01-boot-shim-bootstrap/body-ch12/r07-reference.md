<!-- wf5 {"body_sha": "4e019a4f3c3e4ac348639ef6df59573a7beadafac350a23ec450d38bc02a2007", "commit": "c23984941c9bc3790f0a5bc20aa3f94b215258dd", "dispatch": "ses_wf501bootbodych107refere8d8544d0db91", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r07-0b8d829a/artifact/body-ch12-23d41c7a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r07-0b8d829a/reference.prompt.md": 1.0}, "role": "reference", "round": "r07", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.1 — 两个「为什么不能当最终全局」的反问当场都没有可对照的答案，第二个要翻到 §1.2 的 I1 才结。 — 每个反问后就地补一句答案并回指 §1.2 的 I1，或把反问移入 §1.2。 — 依据: outline-ch12:§1.1
- [P3] §1.3 — 「构造侧（产生者）」与「发送侧」同句并用，两词的分工只在 §2.2 末尾才说明。 — 在首次出现「发送侧」处括注一句命名约定并回指 §2.2，或把 §2.2 的说明前移。 — 依据: outline-ch12:§1.3
- [P3] §1.4 — 自检表「缺项」行的答案栏是模板占位（<缺失的接收对象/不变量/路径行名；无则写“无”>），读者无法按「答案要点」核对。 — 把答案栏写成实际结论（如「无」）或注明该行是练习题。 — 依据: outline-ch12:§1.4
- [P3] §2.0 — 首段与 §1.2 的 I1 段近乎逐字重复（「它不是 `.usermapped` 最终全局，只在启动早期可用」）。 — 改为一句回指 §1.2 的 I1，只保留本节新增的「因此第一段是复制」。 — 依据: outline-ch12:§2.0
- [P3] §2.1 — `svc #00`（`POORMANS_FAILURE_NOTIFICATION`）只有宏名，没有说明这是什么指令、为何算失败通知。 — 补半句「ARM 的监管调用指令，此处作为无安全退出路径的失败通知」。 — 依据: fact:fact#F2
- [P3] §2.2 — 字段表把 `cbi->kmess` 的赋值记在 `pre_init` 名下，而 §1.1 说它是 `get_parameters` 形参 `cbi` 的字段，两处交叉查阅会互相打架。 — 统一写成「`pre_init` 传入 `&kinfo`，`get_parameters` 设 `cbi->kmess = &kmess`」。 — 依据: fact:fact#F1
- [P3] §2.2 — 表只声明「不是全集（全集字段见 param.h）」，未按 scope 指路未列字段去 02/03/06/08 哪篇。 — 补一句未列字段的分派，与 §2.2 大纲一致。 — 依据: outline-ch12:§2.2

## Verdicts
- §1 OK — outline-ch12:§1.0, fact:fact#F1
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F3
- §1.4 OK — outline-ch12:§1.4
- §2 OK — outline-ch12:§2.0, fact:fact#F1
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F2

## Probes
- 缺数字: §2.2 字段表只说「不是全集」，未给 `kinfo_t` 全集字段数与本表覆盖数，读者无法估计遗漏规模
- 回读: §1.1 的「为什么暂存 kmessages 不能当最终全局？」要翻到 §1.2 的 I1 才有答案
- 结构判定: 小节骨架齐全；I1–I4 在 §1.2 集中定义，§2.3 给代码落点索引，§1.4/§2.3 两张表分工清楚，可按 §N.M 跳转

SUBAGENT WORK END
