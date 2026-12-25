<!-- wf5 {"body_sha": "53a3f91b19c27eeed36df39302a4b624801fa471ea5b8239d908082d5b655354", "commit": "9b3f22f1c1a7a728dba072552f2b70b2fef8ce10", "dispatch": "ses_wf502highebodych604navigaf383ab08f9af", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r04-f3866a20/artifact/body-ch6-32c03c1d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r04-f3866a20/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r04", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch6", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "outline-ch6": "5dcea0f94223e2c2c915158db19c5ffa0d376d4f43255c5d9fdee1dda05282ab"}} -->
## Findings
（无）

## Verdicts
- §6 OK — 标题与章首段点明按现象分诊的诊断地图，读者可据此定位分诊表、命令组与章末速查；对照 outline-ch6:§构件声明、code:§Ch2. 四条不变量
- §6.0 OK — 导读说明本章两层结构与前置基础，标题层级可建立进入路径；对照 outline-ch6:§构件声明、outline-ch6:§Ch6 大纲（诊断）
- §6.1 OK — 三列分诊表按症状→怀疑对象→确认动作排列，行号与故障时刻标签可定位；对照 outline-ch6:§6.1、code:§Ch2. 四条不变量
- §6.2 OK — 五组命令以组号注释标出目标、关键行与预期读数，可按组跳读；对照 outline-ch6:§6.2、code:§Ch3. 决策清单
- §小结 OK — 路由表把可观察现象映射回分诊表行号与命令组号，章末收束清楚；对照 outline-ch6:§构件声明、outline-ch6:§Ch6 大纲（诊断）
- §术语 OK — 四条术语均有正文落点，可作为章末速查入口；对照 outline-ch6:§构件声明、outline-ch6:§6.1

## Probes
- 跳读点: §6.2 第五组 GDB 流程可直接定位跳转后 PC/SP 的读法。
- 结构判定: 标题层级依次为 §6、§6.0、§6.1、§6.2、§小结、§术语，节序线性且可按需跳读。
- 孤儿概念: 未发现新增孤儿概念，四个术语均在 §6.1 或 §6.2 有落点。
- 章末结论: §小结路由表与 §术语速查分工清楚，排查后可按现象回查小节。

SUBAGENT WORK END
