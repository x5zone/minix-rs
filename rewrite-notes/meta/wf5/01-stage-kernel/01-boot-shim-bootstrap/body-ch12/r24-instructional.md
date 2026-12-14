<!-- wf5 {"body_sha": "3bc48b7bc2d3857da618cf261d323abed2bf09ad77f6daaef4e911664e587050", "commit": "b6fd4ba945c4df9ba8ba824e2d26068bb9648151", "dispatch": "ses_wf501bootbodych124instru7feb5375ba41", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r24-7c673982/artifact/body-ch12-9785b150.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r24-7c673982/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r24", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
（无）

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、fact:fact#F1；章首段陈述总问题，不是目录复述。
- §1.0 OK — 对照 outline-ch12:§1.0、fact:fact#非主线；三问开场，范围边界清楚，未提前命名破坏形态。
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1；三个对象各给产生/消费/窗口，暂存与最终全局不混。
- §1.2 OK — 对照 outline-ch12:§1.2、fact:fact#F2；I1–I4 各带名称、判据、破坏形态，代码路由明确。
- §1.3 OK — 对照 outline-ch12:§1.3、fact:fact#F2；两条真实 C 路径加一条标注示意的 riscv64 行，并点明「实现各异、语义同一」。
- §1.4 OK — 对照 outline-ch12:§1.4；十一行自检表覆盖三对象/四不变量/三路径加缺项，逐行回指小节。
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）、fact:fact#F1；章首一句承接并以「为什么是复制」引入。
- §2.0 OK — 对照 outline-ch12:§2.0、fact:fact#F1；签名、两次 memcpy、源/目标/长度表齐全，失败粒度止于不变量。
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F2；I4→I2→I3 按代码序展开，NULL 链与 ARM 边界均有标注。
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F5；构造侧记账加逐字段表与大纲约束逐行对应，表题注明非全集。
- §2.3 OK — 对照 outline-ch12:§2.3、fact:fact#F2；五步清单与 §2.1 同序，并与 §1.4 明确分工。

## Probes
- 未落地前置: §1.2 I1 / §2.0 以「BSS 自检」作复制前的时间点；正文只注明细节归 03 篇，未给一句它检查什么，读者只能把它当黑盒。
- 结构判定: Ch1 §1.0→§1.4、Ch2 §2.0→§2.3 的依赖顺序成立；§1.4 自检表、§2.2 字段表、§2.3 清单三层分工清楚，无悬空概念。
- 节序建议: 保持现有节序；§2.1 按 kmain 代码序 I4→I2→I3 并显式说明与 §1.2 定义序不同，不建议改回定义序。
- 构件声明: 大纲声明 Ch1/Ch2 小结为「需要」且正文各有 #### 小结；失败对照声明「无」，正文只在 §1.2 破坏形态列做概念反例，未保留失败对照构件。
- 三架构对照: §1.3 以「实现各异」「语义同一」两段点明共同语义，riscv64 行标「示意」，符合判据。

SUBAGENT WORK END
