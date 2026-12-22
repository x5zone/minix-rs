<!-- wf5 {"body_sha": "f69a1051bf6f97f83ea8da658311df87591d9c367868400052bc3ffcefecaec3", "commit": "9df131098b8b7300931aa29c53f25328ea7bce8e", "dispatch": "ses_wf502higheoutline06readerec0098dedbb8", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r06-03a8680d/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r06", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P1] §5.3 — 教学要点把 riscv64 的入口通路写成「direct leg」，英文 leg 直接搬进中文，等同于禁用词「腿」的直译。最小修法：改成「直达通路」或「低地址入口通路」。依据: §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- [P2] §5.2 — L0–L10 只被说成「布局对账脚本」，而 §5.4 只登记「run_all.sh 不调用 check-layout.sh」，没有写它由 CI 的 kernel-layout-assertions 腿执行，读者会以为这层证据不在任何常规门链里。最小修法：§5.2 边界补一句「L0–L10 由 CI 的 kernel-layout-assertions 腿执行（run_all.sh 不调用），引用时以该腿为证据口径」。依据: code:§Ch4. 衔接声明, §5.4
- [P3] §5.2 — 教学要点要用「L9 跨距 ≠ KERN_SIZE」讲哪层先红，但讲什么给出的失败链是 L5 跨距不 2 MiB 对齐（链接期 ASSERT → L5 → NoKernelPageSize）；跨距小于 KERN_SIZE 且对齐时只有 L9 会红。最小修法：教学要点改用 L5 的例子，或补写 L9 的两种情形（大于常量时链接期 ASSERT 先红，小于且对齐时只有 L9 红）。依据: §本质 / 大纲原则
- [P3] §5.3 — 代码锚点只给了 x86_64 的 `test-higher-half/src/main.rs:main`，而本节按三份测试内核讲；「读串口路标反推启动阶段」的路标发射点 `arch_boot` 也不在锚点里。最小修法：补 aarch64/riscv64 两份 main（或注明 x86_64 为载体代表）与 `os/kernel/src/lib.rs:arch_boot`。依据: §02-higher-half-kernel — Ch5 大纲

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §本质 / 大纲原则, §02-higher-half-kernel — Ch5 大纲
- §构件声明 OK — §构件声明, §02-higher-half-kernel — Ch5 大纲
- §Ch5 大纲（测试） OK — §Ch5 大纲（测试）, §02-higher-half-kernel — Ch5 大纲
- §5.1 OK — §5.1, §本质 / 大纲原则
- §5.2 OPEN — 依据: code:§Ch4. 衔接声明, §5.4
- §5.3 OPEN — 依据: §本质 / 大纲原则, §02-higher-half-kernel — Ch5 大纲
- §5.4 OK — §5.4, §本质 / 大纲原则

## Probes
- 盲重建: 只按本质与知识点清单重建，得到「宿主单测 → 布局断言 L0–L10 → 真机门链 → 机制反向核对」四节，与大纲节序一致。
- 节序对比: §5.1 宿主单测（实际 1 / 依赖图 1）、§5.2 布局契约（2 / 2）、§5.3 真机门链（3 / 3）、§5.4 反向核对（4 / 4）；无分叉。
- 依赖边: §5.1 → §5.2（PT_LOAD、vaddr−paddr、entry 的解析语义先立，L3–L6 才对同一批字段对账）；§5.2 → §5.3（L7 栈顶=__bss_end 与 L9 跨距=KERN_SIZE 是 sp_exact 的派生来源）；§5.1–§5.3 → §5.4（反向核对汇总三层证据）。
- 盲重建分歧: 无；唯一犹豫是 §5.4 能否独立成节，读到「M1–M13 是机制编号、不是设计决策编号」后消除。
- 分叉后果: 若把 §5.4 前置，读者还没有三层证据的上下文，M 行只能读成名词表；现序无此分叉。
- 读者问句: §5.2 引用 §5.4 的反向核对表时 M1–M13 尚未出现，读者要到 §5.4 才知道「机制表」指什么，但 §5.2 只把它当索引，不依赖其内容。
- 读者问句: §5.3 使用 J3 与 kern_stack_top 时，两者分别在 Ch2 与 §5.2 已建立，无依赖倒置。
- 越界: 未发现本章写入别章机制；契约侧只缺 §5.2 的 CI 证据口径，已写成 finding。
- 结构判定: 四节是证据层次的递进（单元 → 契约 → 端到端 → 反向核对），不是并列清单。
- 最强结构风险: §5.2 一段承载 L0–L10 十项，工作记忆负荷最高；但它自称唯一权威清单、§5.4 只做反向索引，分工仍成立。
- 可删句: §5.2 标题括注「L10 仅 x86_64/all 输出」与同节边界句重复，可删括注。
- 回读: §5.4 的 M1–M13 与设计章 M-1–M11 是两套编号，需要回读括注才能区分。
- 未读懂处: §5.4 的「机制表中的收口/布局断言行」没有展开，具体是 M 几要等正文。

SUBAGENT WORK END
