<!-- wf5 {"body_sha": "93dc3430bb2be3ab8ec999530f115adf404ba38e28a1340854b4c2888b874c70", "commit": "ff2bf3e1ffa0a9b8e017b11e8bfb6b7f4d6059d0", "dispatch": "ses_wf501bootoutline01instrudd0be22f4faf", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r01-4fb70d2c/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r01", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "601c4a3bc94323beae1d5763c532457b75efb85195bd311433c0c4ad535ee128", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 — 全文把启动路径写成「腿」、把衔接写成「接缝」（§本质 / 大纲原则、§3.1、§3.3、§3.6、§4.1、§4.4、§4.7、§4.9 都有出现），是禁用直译词。 — 统一改成「通路/出口/通道」与「衔接」。 — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- [P2] §构件声明 — Ch3 小结写「P-1–P-10」，但上游 design v4 只有 P-1–P-8（外加 P-6-A/P-6-B），P-9/P-10 没有出处。 — 改成 P-1–P-8，或先在 design 补上 P-9/P-10 并同步编号。 — 依据: code:§Ch3. 决策清单, §构件声明
- [P2] §3.2 — §3.2.1 以「P-9」立论、引「P-10」，并说「两个 C 布局占位」，这些都与 design v4 的 P-7/P-8（五个有读者字段 + 一个 4 B _padding）对不上。 — 按 design 的 P-7/P-8 重写这三处，或先更新 design 再引用。 — 依据: code:§Ch3. 决策清单, §3.2
- [P1] §3.7 — 跨镜像接收面写成「解码时校验，再 store 与建表」，与 design D-I4 的「decode/store 后、resume/消费前校验」顺序相反，§4.1 的链也没有画出校验点。 — 按 D-I4 统一顺序，并在 §4.1 链上标出校验位置。 — 依据: code:§Ch2. 四条不变量, §3.7
- [P2] §3.1 — 把 C 侧启动协议概括成「仍是 Multiboot」；C 的 32 位端口是 i386（Multiboot）与 earm（bootargs），这样写会让读者以为只有一条。 — 注明「只谈 i386」或补上「earm 走 bootargs」。 — 依据: fact:fact#F4, code:§Ch1. 核心抽象
- [P3] §3.2 — §3.2.1 的「台帐」应作「台账」，「五个 used 字段」应写「五个有读者字段」。 — 改这两个词。
- [P3] §3.2 — §3.2.2 的代码锚点末项「正文 §3.2.2 的十条对照表」不是代码锚点。 — 删掉，或移到教学要点。
- [P3] §4.6 — 「交棒点」与全文的「交接」「换手」是同一概念的三种叫法。 — 统一成「交接点」或「换手点」。

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OPEN — 依据: §本质 / 大纲原则（全文禁用词，见 Findings）
- §本质 / 大纲原则 OK — 对照 code:§Ch1. 核心抽象、§构件声明：三份数据 + 一条衔接与类型边界都成立。
- §构件声明 OPEN — 依据: code:§Ch3. 决策清单
- §Ch3 大纲（设计决策） OK — 对照 code:§Ch3. 决策清单、§3.8：设计决策都有落点，失败对照只在 §3.8。
- §3.1 OPEN — 依据: fact:fact#F4, code:§Ch1. 核心抽象
- §3.2 OPEN — 依据: code:§Ch3. 决策清单
- §3.3 OK — 对照 code:§Ch3. 决策清单、fact:fact#F5：两张内存表的消费语义与来源记录对得上。
- §3.4 OK — 对照 code:§Ch3. 决策清单、§3.6：分配器换手与机制标量的分工成立。
- §3.5 OK — 对照 code:§Ch3. 决策清单、§3.6：取件语义与单向依赖成立。
- §3.6 OK — code:§Ch3. 决策清单
- §3.7 OPEN — 依据: code:§Ch2. 四条不变量
- §3.8 OK — 对照 code:§Ch3. 决策清单、§3.7：四类失败反例与不变量逐条对位。
- §Ch4 大纲（实现） OK — 对照 code:§Ch4. 衔接声明、§4.1：入口、两条接收链与 01/02 分界一致。
- §4.1 OK — code:§Ch4. 衔接声明
- §4.2 OK — code:§Ch4. 衔接声明
- §4.3 OK — 对照 code:§Ch3. 决策清单、§3.5：取件实现与复制边界分开讲，层选择留在 §3.5。
- §4.4 OK — 对照 code:§Ch1. 核心抽象、§3.7：两条构造路径共用接收类型。
- §4.5 OK — 对照 code:§Ch3. 决策清单、§4.4：六个落地区与两条接收路径接得上。
- §4.6 OK — 对照 code:§Ch2. 四条不变量、§3.4：arena 与 bump 续接一致。
- §4.7 OK — 对照 code:§Ch4. 衔接声明、fact:fact#F1：C 接收点与 01/02 分工一致。
- §4.8 OK — code:§Ch4. 衔接声明
- §4.9 OK — 对照 code:§Ch4. 衔接声明、§3.8：边界清单不重开失败对照。
- §审查 OK — 对照 §01-boot-shim-bootstrap — Ch3&&Ch4 大纲：三视角、冻结条件与自检项写全。

## Probes
- 前置缺口: §3.1 的 C 侧边界只写 Multiboot，未提 earm 的 bootargs；写正文时需一句限定。
- 最强结构风险: §4.2 九个动作压在一条列表项里，读者一次要装下九个函数名；但 §4.1 先给调用链骨架、每个动作又按产出/归属/失手展开，分段可读，故不判 H1。
- 可删句: 无。
- 回读: §3.7 的门链读了两遍，跨镜像接收面的校验与 store 顺序仍与 design D-I4 相反。

SUBAGENT WORK END
