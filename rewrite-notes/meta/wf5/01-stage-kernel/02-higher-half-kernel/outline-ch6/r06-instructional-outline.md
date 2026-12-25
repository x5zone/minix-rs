<!-- wf5 {"body_sha": "1442f83872d745d1ce20987a06156b33ef491e2ff6267bed4e6d7f2926963228", "commit": "1d1d24198901edac1a2ff48a2d94734c546e8c44", "dispatch": "ses_wf502higheoutline06instru52a59d2ef49c", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch6/r06-8fb8375f/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r06", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch6", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-higher-half-kernel — Ch6 大纲 OK — 依据: code:§Ch2. 四条不变量, fact:fact#F3, fact:fact#F4
- §本质 / 大纲原则 OK — 依据: code:§Ch1. 核心抽象, fact:fact#F3
- §构件声明 OK — 依据: code:§Ch2. 四条不变量, fact:fact#F3
- §Ch6 大纲（诊断） OK — 依据: fact:fact#F1, fact:fact#F3, fact:fact#F4
- §6.1 OK — 依据: fact:fact#F3, fact:fact#F4, code:§Ch4. 衔接声明
- §6.2 RESOLVED — F-3612ffd9ed8e — "直核入口通路（低地址入口）的 `la` 先取到低地址"

## Probes
- 前置缺口: §6.1 的三个故障时刻依赖 §4.3/§4.4 与 §2.3/§2.4 的既有前置，本章以回指衔接，未重述。
- 结构判定: §6.1 分诊表由症状指向怀疑对象再指向 §6.2 命令组，§6.2 按五组命令展开，节序与依赖方向成立。
- 最强结构风险: §6.2 五组命令横跨 readelf、链接脚本、check-layout.sh 与 QEMU/GDB 四类工具，易碎成工具清单；大纲以「静态布局→动态异常→GDB 读值」失败现场与每组回答哪一层的教学要点串成单一排查链，故仍成立。
- 回读: §6.1 的学会什么落在选出怀疑对象与下一条确认命令，§6.2 的学会什么落在复算读数与按 FAIL 归属判据，两节目标无重复。
- 可删句: 无——§6.1 诊断注记区分入口标记与阶段路标，§6.2 常量计算给出不读链接脚本的独立复核。

SUBAGENT WORK END
