<!-- wf5 {"body_sha": "1d97ad43a1a98811051394c13f4fec56538b105f546755065609acd39e988302", "commit": "a1a343605f9dbb2b4eb4c3a244cc7c3c05e195a0", "dispatch": "ses_wf502highebodych315naviga03382e819395", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r15-9080d1f5/artifact/body-ch34-fe45edea.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r15-9080d1f5/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r15", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §4.5 — 「本篇主线的终点在这里」写在 §4.5.1 之前，而 §4.5.1 又回到入口寄存器表、跨镜像交接表与按交付形态的构建产物，读者会把这句话当成全章收束而跳过它。最小修法：把这句移到 §4.5.1 末尾，或改成「状态表到此收束主线；§4.5.1 补入口寄存器与构建产物」。依据: §4.5

## Verdicts
- §3 OK — §3, §4.6, outline-ch34:§本质 / 大纲原则
- §3.0 OK — §3.0, §3.1, code:§Ch2. 四条不变量
- §3.1 OK — §3.1, outline-ch34:§3.1, fact:fact#F1
- §3.2 OK — §3.2, outline-ch34:§3.2, fact:fact#F4
- §3.3 OK — §3.3, §3.5, outline-ch34:§3.3
- §3.4 OK — §3.4, outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — §3.5, §4.1, outline-ch34:§3.5
- §3.6 OK — §3.6, §4.3, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.7 OK — §3.7, §4.4, code:§Ch4. 衔接声明
- §3.8 OK — §3.8, §4.5, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — §3.1, §3.2, §小结
- §小结 OK — §3.1, §3.2, §3.4, §3.6, §3.8
- §术语 OK — §3.1, §3.3, §3.5, §3.6
- §4 OK — §4, §4.6, outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — §4.0, §3.4, §3.6
- §4.1 OK — §4.1, §3.1, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OK — §4.2, §3.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.3 OK — §4.3, §3.6, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.4 OK — §4.4, §3.7, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.5 OK — §4.5, §3.8, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — §4.6, §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §小结 OK — §4.1, §4.3, §4.5
- §术语 OK — §4.3, §4.5, §4.6

## Probes
- 跳读点: §4.5 状态表——确认跳转完成时 PC/SP/分页/保护结构/中断的当前值，直接读这张表，不必回读 §4.3/§4.4。
- 结构判定: Ch3 的八节各自以「C 侧的负担」开头、可独立跳读；Ch4 的 §4.5.1 放在「主线终点」之后，是本节唯一的次序回摆（见 Findings）。

SUBAGENT WORK END
