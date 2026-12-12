<!-- wf5 {"body_sha": "874d6f63d1a81adc30cd34b272ab4fe8a6ac8fcff26644f9df216a9e0c4fb47a", "commit": "0fcfccc608b3721be637c9a999ca35c00ba56ca4", "dispatch": "ses_wf501bootbodych113editor1b246f5e61eb", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r13-a5f8f3be/artifact/body-ch12-c7b2b102.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r13-a5f8f3be/editor.prompt.md": 1.0}, "role": "editor", "round": "r13", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §2.3 — Ch2 小结只列四条不变量的代码落点，未按大纲收束三个对象的产生/消费/窗口，读者只读小结带不走对象窗口 — 在小结补一句「`kinfo`/`kmessages` 仍是暂存→`.usermapped`，`image[]` 随内核镜像常驻」 — 依据: outline-ch12:§构件声明, outline-ch12:§2.3
- [P3] §1.1 — 「暂存副本只在 `pre_init` 到 `kmain` 之间有效」的「有效」易被读成内存寿命（暂存被回收），而 I1 的理由是「不再被当作依据」 — 改成「只在 `pre_init` 到 `kmain` 之间被当作依据」 — 依据: §1.2, fact:fact#F2
- [P3] §1.2 — I4 表「未知非空 `board` 名被映射为 0 当板号」语序不顺 — 改成「未知非空 `board` 名被当成板号 0」 — 依据: fact:fact#F2
- [P3] §1.2 — 三处 `[BKL_LOCK()]` 锚点指向 `smp.c`（使用点），宏定义在 `spinlock.h`，读者按锚点找不到定义 — 统一改指 `minix3/minix/kernel/spinlock.h`（或去掉链接只留符号名） — 依据: §1.2, §2.1
- [P3] §1.3 — 「三个接收对象要准备成的形状」与「同一个 `kinfo_t`」把「形状同一」说成「对象同一/由构造侧准备」，读者可能以为 `image[]` 也由引导路径产出 — 分别改成「三个接收对象最终要呈现的形状」与「同一种 `kinfo_t` 形状」 — 依据: §1.1, fact:fact#F1
- [P3] §1.4 — 「末行“缺项”是元信息，不回指小节」是写作策略元注释（style.md「不写过程痕迹」），表格回指列已用「—」表达 — 删除该句 — 依据: outline-ch12:§1.4, §1.4
- [P3] §2.0 — 「失败形态不是“少复制一个字段”，而是复制链上的哪一步」搭配不完整 — 改成「而是复制链断在哪一步」 — 依据: outline-ch12:§2.0

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, fact:fact#F1
- §1.0 OK — outline-ch12:§1.0, fact:fact#F1
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F1
- §1.4 OK — outline-ch12:§1.4, outline-ch12:§构件声明
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OPEN — 依据: outline-ch12:§构件声明, outline-ch12:§2.3

## Probes
- 可删句: §1.1 末段「三个对象的产生者与窗口差异已在上文逐项说明，这里只留一条线索……」主要是回指与预告，删掉不丢事实，§2.2 另有字段入口。
- 结构判定: Ch1/Ch2 的小结都在（§1.4 后、§2.3 后）；Ch1 小结是单段总纲，覆盖三对象/四不变量/路径三类结论但未点名具体项，语义上仍承担收束，故只记 §2.3 的 P2。
- 回读: §2.1 的三步表与 §2.3 的五步表前三条同构，读者会第二次读到 I4→I2→I3 的顺序；这是大纲要求的索引复述，不另立 finding。

SUBAGENT WORK END
