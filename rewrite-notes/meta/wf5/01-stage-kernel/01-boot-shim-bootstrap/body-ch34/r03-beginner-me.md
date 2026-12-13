<!-- wf5 {"body_sha": "26c1233b129c9fb6113e5789929cfaa8c1c7438436baa559aa7bfe3cca5e4589", "commit": "9ef6d0b8ac0c6869ab09d26fc73221c9c653fb40", "dispatch": "ses_wf501bootbodych303beginn5987365651eb", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r03-28f22831/artifact/body-ch34-1af0718e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r03-28f22831/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P1] §4.3 — 大纲 §4.3A 承诺的直核准备段（DTB 几何门序、`bump_alloc_pages` × 3、填表顺序）与失败覆盖表在正文没有完整落点，读者拿不到「几何 → 摆件 → 填表 → 发布」这条顺序。 — 在 §4.3 后或 §4.4 开头补回该顺序与覆盖表。 — 依据: outline-ch34:§4.3A, outline-ch34:§Ch4 大纲（实现）
- [P2] §3.2 — §3.2.3.1 的 `DTB_SOURCE_CAP = DTB_MEMMAP_MAX × 3 + DTB_MRB_MAX` 里 MRB 全章无定义（§3.7 又出现「MRB 保留区」），读者无法核对 8 × 3 + 16 = 40。 — 首次出现处给一句定义或指向定义处。 — 依据: §3.2, outline-ch34:§3.2
- [P2] §3.5 — §3.5.1 给了 `FileBytes` 两个变体与所有权表，却没有回答「为什么不用 `Cow`」；大纲 §3.5 把 P-6-A 的取舍（`Cow` 的 `to_mut`/`make_mut`/`From` 会把 U-Boot 借用路径静默变成堆拷贝）列为学习目标。 — 在 `FileBytes` 表后补一两句该取舍。 — 依据: outline-ch34:§3.5, code:§Ch3. 决策清单
- [P3] §3.1 — `arena` 在 §3.1 交接表首次出现时没有定义，完整定义「三条 v1 路径交接用的八页物理区」到 §4.6 才给出。 — 首次出现处补半句定义并指向 §3.2.3/§4.6。 — 依据: §3.1, outline-ch34:§3.1
- [P3] §3.2 — §3.2.2 的字段计数链「16 → 13 → 14 → 10」没有交代起点 16 的口径，读者只能把它当既成数字。 — 补一句 16 的口径，或删掉 16 只保留 13 → 14 → 10。 — 依据: §3.2, code:§Ch3. 决策清单
- [P3] §3.4 — §3.4.1 首次用 `VMA=LMA` 时，本章只解释过「执行地址/装载地址」，没有把缩写对上。 — 首次出现写成「执行地址=装载地址（VMA=LMA）」。 — 依据: §3.4, outline-ch34:§3.4
- [P3] §4.7 — §4.7 的映射表与尾注用 `AP`（「AP 启动跳板」「AP 停车邮箱」）而没有展开，初学者不知道它指应用处理器。 — 首次出现处写「AP（应用处理器）」。 — 依据: §4.7, outline-ch34:§4.7

## Verdicts
- §3 OK — §3, outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — §3.1, outline-ch34:§3.1, fact:fact#F4
- §3.2 OPEN — 依据: §3.2, outline-ch34:§3.2
- §3.3 OK — §3.3, outline-ch34:§3.3, fact:fact#F5
- §3.4 OK — §3.4, outline-ch34:§3.4, fact:fact#F5
- §3.5 OPEN — 依据: outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — §3.6, outline-ch34:§3.6, fact:fact#F3
- §3.7 OK — §3.7, outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — §3.8, outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — §4, outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — §4.1, outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — §4.2, outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 OPEN — 依据: outline-ch34:§4.3A, outline-ch34:§Ch4 大纲（实现）
- §4.4 OK — §4.4, outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — §4.5, outline-ch34:§4.5, code:§Ch4. 衔接声明
- §4.6 OK — §4.6, outline-ch34:§4.6, code:§Ch3. 决策清单
- §4.7 OK — §4.7, outline-ch34:§4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — §4.8, outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — §4.9, outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 未读懂处: §3.2.3.1 `DTB_MRB_MAX`：MRB 的全文与含义在本章无处可查，8 × 3 + 16 = 40 只能当黑盒接受。
- 回读: §4.4 `kern_stack_top` 三条语义一段：第一遍分不清「镜像尾」「引导栈顶」「C 对应量」，第二遍才拼起来。
- 可删句: §3.2.2「已删除的 `KernelInfo.user_sp` 曾与 `KinfoStruct.user_sp` 同名不同物……」是历史叙事，第一次读可跳过。
- 结构判定: Ch3 最密的表格在 §3.2 与 §3.4，Ch4 在 §4.4–§4.6；每节仍有可跟的骨架句，没有整节读不下去。

SUBAGENT WORK END
