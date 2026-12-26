<!-- wf5 {"body_sha": "dc799cb6c3132b9ed1d534d5b6fc407b139499b67ba33cd51b58debe69405c1e", "commit": "f748ef41a0d7c84a9855dc8814ec1a6ca6a1e84a", "dispatch": "ses_wf502highebodych509instru22bc428d730a", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r09-f87f006f/artifact/body-ch5-6d72a1c3.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r09-f87f006f/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r09", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch5", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.4 — M7 行标题与“现有证据”写「BSS 清零」，“需要证明什么”却写「NOBITS 区清零」，同一对象两个名字，章内与术语表都没有定义 NOBITS — 最小修法：统一为「BSS（NOBITS）区清零」或全部写成「BSS 区」 — 依据: §5.4, outline-ch5:§5.4
- [P3] §5.0 — 「小节号是本章的入口」把查表索引写成「入口」，句子读不通，还与 §5.3 定义的术语「入口面」撞词 — 最小修法：改为「表中 § 号只是查证据的索引，不代表一一对应」 — 依据: §5.0, outline-ch5:§Ch5 大纲（测试）

## Verdicts
- §5 OK — outline-ch5:§本质 / 大纲原则, outline-ch5:§构件声明, code:§Ch2. 四条不变量
- §5.0 OK — §5.0, outline-ch5:§Ch5 大纲（测试）, code:§Ch2. 四条不变量
- §5.1 OK — §5.1, outline-ch5:§5.1, code:§Ch4. 衔接声明
- §5.2 OK — §5.2, outline-ch5:§5.2, code:§Ch3. 决策清单
- §5.3 OK — §5.3, outline-ch5:§5.3, code:§Ch4. 衔接声明
- §5.4 OK — §5.4, outline-ch5:§5.4, code:§Ch2. 四条不变量
- §小结 OK — §小结, outline-ch5:§构件声明, outline-ch5:§Ch5 大纲（测试）
- §术语 OK — §术语, outline-ch5:§构件声明, §5.1

## Probes
- 未落地前置: §5.3 判据表与 §5.4 M11/M13 直接使用 `RSP ≡ 8 (mod 16)`、`RDI/X0/A0` 等三架构 ABI 约定，§5.0 阅读基础未声明这项前置。
- 结构判定: 按 §5.0 证据地图 → §5.1–§5.3 三层证据 → §5.4 反向核对 → 小结/术语通读，节序与大纲一致，三架构对照在 §5.3 明确写「语义同一、表达式因架构而异」，宣言表“失败对照：无”未被另立为失败对照节。
- 回读: §5.4 M 表 14 行横跨四列，查 M14 与 J1–J4 归属时要来回翻一次，工作记忆负荷集中在 §5.4 两表。

SUBAGENT WORK END
