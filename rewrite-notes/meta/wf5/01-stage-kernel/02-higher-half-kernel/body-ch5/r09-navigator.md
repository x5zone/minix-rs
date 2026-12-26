<!-- wf5 {"body_sha": "72763e79755a91c8892e389dc718fa6f9708b9dedaca36ab8dffd77eac181eb0", "commit": "f748ef41a0d7c84a9855dc8814ec1a6ca6a1e84a", "dispatch": "ses_wf502highebodych509naviga857e61f9e49c", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r09-f87f006f/artifact/body-ch5-6d72a1c3.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r09-f87f006f/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r09", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch5", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
（无）

## Verdicts
- §5 OK — 对照 §5. 测试、§5.0、outline-ch5:§本质 / 大纲原则
- §5.0 OK — 对照 §5.0、§5.1、§5.2、§5.3、§5.4、outline-ch5:§Ch5 大纲（测试）
- §5.1 OK — 对照 §5.1、§5.0、outline-ch5:§5.1、code:§Ch4. 衔接声明
- §5.2 OK — 对照 §5.2、§5.0、outline-ch5:§5.2、code:§Ch4. 衔接声明
- §5.3 OK — 对照 §5.3、§5.0、outline-ch5:§5.3
- §5.4 OK — 对照 §5.4、§5.0、outline-ch5:§5.4、code:§Ch2. 四条不变量
- §小结 OK — 对照 §小结、§5.0、outline-ch5:§构件声明
- §术语 OK — 对照 §术语、§5.0、outline-ch5:§构件声明

## Probes
- 跳读点: §5.0 证据地图表给出 J1–J4 → §5.2/§5.3/§5.4 的入口，可按不变量跳到对应证据层。
- 结构判定: 章标题、章首段与五个节标题能建立「宿主测试→布局契约→真机门→反向核对表」的三层证据地图，节序可跳读。
- 孤儿概念: L0–L10、J1–J4、M1–M14、入口面在首次进入正文处都有指路或定义。
- 章末结论: 小结把静态布局契约与真机行为门分开收束，并指回 §5.4 的覆盖边界。
- 回读: §5.2 的 L9 两种失败情形单独成段，读到 L5/L9 失配时无须回查表格即可分层定位。

SUBAGENT WORK END
