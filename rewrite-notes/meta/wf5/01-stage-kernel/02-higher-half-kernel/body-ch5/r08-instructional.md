<!-- wf5 {"body_sha": "8a0c4cf5fab142812e7db9df0d60f42991ba6f3ba09bb53e285f00ea9f3e28d9", "commit": "2c51fc461ee0a96d63b0749f8ad38402a5cac9b5", "dispatch": "ses_wf502highebodych508instru88221d35d481", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r08-b8efa809/artifact/body-ch5-0009a4fe.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r08-b8efa809/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r08", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch5", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
（无）

## Verdicts
- §5 OK — 依据: outline-ch5:§5.4, code:§Ch2. 四条不变量
- §5.0 OK — 依据: outline-ch5:§5.4, code:§Ch2. 四条不变量
- §5.1 OK — 依据: outline-ch5:§5.1, code:§Ch3. 决策清单
- §5.2 OK — 依据: outline-ch5:§5.2, code:§Ch4. 衔接声明
- §5.3 OK — 依据: outline-ch5:§5.3, code:§Ch4. 衔接声明
- §5.4 OK — 依据: outline-ch5:§5.4, code:§Ch2. 四条不变量
- §小结 OK — 依据: outline-ch5:§5.4, code:§Ch2. 四条不变量
- §术语 OK — 依据: outline-ch5:§构件声明, outline-ch5:§5.4

## Probes
- 新概念依赖: 章首以宿主测试、布局契约 L0–L10、真机串口路标三层立总图，§5.1→§5.2→§5.3 逐层展开，§5.4 反向核对收口，未见悬空概念
- 引入顺序: §5.0 先给 J1–J4 证据地图与阅读基础，再按宿主→静态契约→真机→机制反查推进，节序合理
- 章末掌握物: 小结三条收束三层证据分工与边界，术语七条覆盖 L0–L10、J1–J4、M1–M14、宿主测试、入口面、test-higher-half、链尾证据
- 工作记忆负荷: 判据表与关键长句已拆分，段落层次可一次读完，未见新的回读负担
- 三架构语义: §5.3 表头与第 109 行点明捕获语义相同、表达式因架构而异，§5.2 的 L9 注明三架构同判
- 未落地前置: 无——正文所需前置均能在本篇前章找到落点，未见悬空前置
- 可删句: 无——各段均承担证据边界、判据或失败代价的说明
- 结构判定: 章首段、§5.0 导读、§5.1–§5.4 按证据层递进，H3 小结与术语收束全章，节序无需调整

SUBAGENT WORK END
