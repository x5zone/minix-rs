<!-- wf5 {"body_sha": "086ab6c0e5c1ca545d7b5f52fa20188166f868656fee49e9710d13ac129f87ee", "commit": "b74bd41e5fc5bc91bcc75bdcdc92cb642fad028f", "dispatch": "ses_wf501bootbodych101naviga499ca559c9b3", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r01-b95289aa/artifact/body-ch12-dd4298ff.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r01-b95289aa/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r01", "rules": "5c1fcd6749d0d48e", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.0 — 首次出现的“`.usermapped` 最终全局”未像 §1.1 那样附“链接节名归 02 篇”的指路，首遇读者会短暂停顿定位该名词层级。 — 在 §1.0 首次出现处补一句括注“（链接节名归 02 篇）”或前移 §1.1 的同款说明。 — 依据: outline-ch12:§1.0, §1.0

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.0；章题给出地图，首段点明交接成败在数据而非跳转，可建立阅读预期。
- §1.0 OK — 依据: outline-ch12:§1.0, §1；三问开场与范围边界清楚，把 cstart 内部与 02 篇排除，节序可跳读。
- §1.1 OK — 依据: outline-ch12:§1.1, fact:fact#F1；三个接收对象按“谁产生/谁消费/可用窗口”落位，名词首现即释义，无孤儿概念。
- §1.2 OK — 依据: outline-ch12:§1.2, fact:fact#F2；I1–I4 表给出名称/判据/破坏形态，编号与后文回收点一致，可按条跳读。
- §1.3 OK — 依据: outline-ch12:§1.3, fact:fact#F3；两条真实 C 路径加 riscv64 示意路径对照“实现各异、语义同一”，示意标注醒目。
- §1.4 OK — 依据: outline-ch12:§1.4, outline-ch12:§1.1；自检表分组回收 §1.1–§1.3，末行缺项与三问回收点收束清楚。
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 实现）, outline-ch12:§2.0；章首直入 kmain 第一段两次 memcpy，与 Ch1 三问承接自然。
- §2.0 OK — 依据: outline-ch12:§2.0, fact:fact#F1；先给签名与复制动机，再贴代码与源/目标/长度表，I1 落点可定位。
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F2；按 I4→I2→I3 展开并说明与定义序不同，步骤表回收三步。
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F5；驱动问题引入后给节选与字段映射表，标注非全集与不列表字段去向。
- §2.3 OK — 依据: outline-ch12:§2.3, outline-ch12:§2.1；五步代码层清单与 §1.4 概念层分工写明，行序与 kmain 一致。

## Probes
- 跳读点: §1.4（自检表）— 11 行表格把对象/不变量/路径/缺项压成一页地图，先扫表再回跳 §1.1–§1.3 是最省时的读法。

SUBAGENT WORK END
