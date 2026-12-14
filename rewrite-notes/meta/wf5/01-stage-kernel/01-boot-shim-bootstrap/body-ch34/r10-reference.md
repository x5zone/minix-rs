<!-- wf5 {"body_sha": "bd7478413f154cf74eccae123f3c9bc7bd8d4bb8ac7e6975f1edc8277f62a40a", "commit": "86d670fa57fee81774e3cf79b60b8a6b70ef4f20", "dispatch": "ses_wf501bootbodych310refered85be226fee0", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r10-4e9b2afa/artifact/body-ch34-f92a44eb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r10-4e9b2afa/reference.prompt.md": 1.0}, "role": "reference", "round": "r10", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §3.2 — 补上 `vir_kern_start` 行后台账已是 20 行 / 23 个字段，但同段「被删的 22 个字段（19 行）」、前文「逐个去向见本节 22 字段表」与后文「22 个退场字段」「见本节上方的 22 字段表」均未同步，读者拿声明的闭合数去核台账仍然对不上。 — 最小修法：把三处「22」改成 23、「19 行」改成 20 行，或在章句注明 `vir_kern_start` 不在 22 字段口径内。 — 依据: outline-ch34:§3.2

## Verdicts
- §3 OK — 依据: outline-ch34:§Ch3 大纲（设计决策）, outline-ch34:§本质 / 大纲原则
- §3.1 OK — 依据: outline-ch34:§3.1
- §3.2 RESOLVED — F-ca53885834d6 — "已随 GET_KINFO 载荷收窄删除；内核位置改由 `kern_virt_base` 承载"
- §3.2 OPEN — 依据: outline-ch34:§3.2
- §3.3 OK — 依据: outline-ch34:§3.3
- §3.4 OK — 依据: outline-ch34:§3.4
- §3.5 OK — 依据: outline-ch34:§3.5
- §3.6 OK — 依据: outline-ch34:§3.6
- §3.7 OK — 依据: outline-ch34:§3.7
- §3.8 OK — 依据: outline-ch34:§3.8
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现）
- §4.1 OK — 依据: outline-ch34:§4.1
- §4.2 OK — 依据: outline-ch34:§4.2
- §4.3 OK — 依据: outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 依据: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — 依据: outline-ch34:§4.4
- §4.5 OK — 依据: outline-ch34:§4.5
- §4.6 OK — 依据: outline-ch34:§4.6
- §4.7 OK — 依据: outline-ch34:§4.7
- §4.8 OK — 依据: outline-ch34:§4.8
- §4.9 OK — 依据: outline-ch34:§4.9

## Probes
- 缺数字: §4.5 — `SOURCE_RECORD_STORE` 只写「296 条（每条 72 B）」，没给落地区总字节，与 §3.2.3.1 的 `WIRE_SOURCES_END = 29184` 对账要读者自己乘 296×72。
- 回读: §4.7 — `overlaps` 行把 C 的两类检查对到「防线 A/B/C/D」，但 A–D 只在 §4.3 正文一句话里定义，从 §4.7 表跳来查要回 §4.3。
- 回读: §4.6 — 「续游标不重发页」回指 §3.4、`Step 0` fail-closed 回指 §3.4.2，随机读 §4.6 需回跳两节。
- 结构判定: 各节首段都先给本节要答的问题与上游指针，§4 章首还列「入口链→九动作→取件→直核准备→…→边界」阅读顺序，随机打开小节可在一到两次跳转内定位答案。

SUBAGENT WORK END
