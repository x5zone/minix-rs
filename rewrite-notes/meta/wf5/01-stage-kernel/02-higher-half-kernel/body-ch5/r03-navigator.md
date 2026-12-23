<!-- wf5 {"body_sha": "be90b9b0545b065d77aca3c139fd91359539e51b5d31dd5535234112cada6974", "commit": "5baadffc8bd453b6a0a202a20f2eed9727804975", "dispatch": "ses_wf502highebodych503naviga5f3cf4cbd74e", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r03-5af16f27/artifact/body-ch5-3ae017fc.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r03-5af16f27/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r03", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.0 — 「本章导读」下唯一的子标题是「问题入口」，内容却是 J1–J4 证据分布表与阅读基础，标题与内容不对应。 — 改为「证据地图」或「阅读前准备」。 — 依据: §5, §5.0
- [P3] §5.2 — L9 行同时用「直核面」与「自引导面」指常量副本，两个名字在本章都没有解释，读者无法判断是否同一对象。 — 统一用大纲已有的「自引导面」，或在首次出现处定义「直核面」并让 §5.4 的 M10 沿用同名。 — 依据: §5.2, §5
- [P3] §5.4 — 「失败现场如下」与「可用以下命令复算」是全章级内容，却无子标题地挂在 §5.4 表后，扫标题时找不到。 — 加 `#### 失败现场` / `#### 复算命令`，或移到章级位置。 — 依据: §5.4, §5
- [P3] §小结 — 小结只点名 J3 的证据边界，没有指到 §5.4 已登记的 M1/M3/M4/M7/M9/M11 部分覆盖，单读小结会漏掉其余边界。 — 加一句「其余部分覆盖项见 §5.4」。 — 依据: §小结, §5.4

## Verdicts
- §5 OK — 依据: §5.0, outline-ch5:§本质 / 大纲原则
- §5.0 OK — 依据: §5, §5.0
- §5.1 OK — 依据: §5.1, outline-ch5:§5.1
- §5.2 OK — 依据: §5.2, outline-ch5:§5.2
- §5.3 OK — 依据: §5.3, outline-ch5:§5.3
- §5.4 OK — 依据: §5.4, outline-ch5:§5.4
- §小结 OK — 依据: §小结, outline-ch5:§构件声明
- §术语 OK — 依据: §术语, outline-ch5:§构件声明

## Probes
- 跳读点: §5.2 的 L0–L10 表与 §5.4 的 M1–M13 表；查证据先看这两张表，再回 §5.1/§5.3 找测试族。
- 结构判定: 5.0 导读 → 5.1 宿主 → 5.2 布局 → 5.3 真机 → 5.4 反转表 → 小结/术语，顺序可跳读，章末有收口。
- 回读: §5.1 第 45 行的代表项说明需对照上面的三族/四族表。

SUBAGENT WORK END
