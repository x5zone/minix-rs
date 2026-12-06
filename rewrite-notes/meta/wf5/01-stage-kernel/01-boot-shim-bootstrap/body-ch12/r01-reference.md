<!-- wf5 {"body_sha": "da049d1e64e0854522344827afca949c7fcf7a39cb79ac1bc1b7a191e4c1f65e", "commit": "b74bd41e5fc5bc91bcc75bdcdc92cb642fad028f", "dispatch": "ses_wf501bootbodych101refere8082ff7414d0", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r01-b95289aa/artifact/body-ch12-dd4298ff.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r01-b95289aa/reference.prompt.md": 1.0}, "role": "reference", "round": "r01", "rules": "5c1fcd6749d0d48e", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P1] §2.3 — 清单行序与 kmain/大纲契约不符：I4 被列末尾，但应为“复制→I4→I2→I3”。 — 最小修法：按大纲重排为 6 行（复制kinfo、复制kmess、I4映射、sizeof断言、boot_procs覆盖、cstart边界）并补表头说明。 — 依据: outline-ch12:§2.3, outline-ch12:§2.1
- [P2] §1 — 章题定死“三条构造路径”，与主线“多条路径、身份/数量由 Ch3 锚定（本篇对照2实+1示意）”不一致，易被误读为总数。 — 最小修法：改为“三条对照路径（两条真实+一条示意）”或对齐 ML-3 表述。 — 依据: outline-ch12:§本质 / 大纲原则, outline-ch12:§1.3

## Verdicts
- §1 OPEN — 章题路径计数与 ML-3 限定冲突。 — 依据: outline-ch12:§本质 / 大纲原则, outline-ch12:§构件声明
- §1.0 OK — 对照范围/三问与下游边界一致。 — 依据: outline-ch12:§1.0, fact:fact#F2, fact:fact#非主线
- §1.1 OK — 三对象身份/窗口/消费者与 fact 一致。 — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 四条不变量判据与破坏形态覆盖 I1–I4。 — 依据: outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — 两条真实路径+一条示意路径对照，语义同一落点清楚。 — 依据: outline-ch12:§1.3, fact:fact#F3, outline-ch12:§本质 / 大纲原则
- §1.4 OK — 自检表可回收三问并覆盖对象/不变量/路径。 — 依据: outline-ch12:§1.4, fact:fact#F1, fact:fact#F2
- §2 OK — 章首承接到 kmain 第一段，定位清晰。 — 依据: outline-ch12:§2.0, fact:fact#F1
- §2.0 OK — 两次 memcpy 的源/目标/长度与 I1 落点可查。 — 依据: outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — I4→I2→I3 展开顺序与代码先后/失败形态一致。 — 依据: outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — 字段表回扣 I1/I2/I4 与构造侧记账，范围边界明确。 — 依据: outline-ch12:§2.2, fact:fact#F5, fact:fact#F1
- §2.3 OPEN — 清单顺序违背大纲“复制→I4→I2→I3”契约。 — 依据: outline-ch12:§2.3, outline-ch12:§2.1

## Probes
- 缺数字: §2.2 / minix3/minix/include/minix/param.h — 未给出 param_buf/memmap 等字段容量上限，速查边界时需回读头文件。

SUBAGENT WORK END
