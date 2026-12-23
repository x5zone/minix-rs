<!-- wf5 {"body_sha": "febf546709d7ed82ba54776e3672ffcf92a6a20f15de1c8c0e289e57da765528", "commit": "e73e335e5ed5b1ff52b082f095922a2433d8ddc7", "dispatch": "ses_wf502highebodych317naviga215ff13dcb80", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r17-85e95bc9/artifact/body-ch34-08a0e85d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r17-85e95bc9/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r17", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
（无）

## Verdicts
- §3 OK — §3, §3.0, outline-ch34:§本质 / 大纲原则
- §3.0 OK — §3.0, outline-ch34:§本质 / 大纲原则
- §3.1 OK — §3.1, outline-ch34:§3.1
- §3.2 OK — §3.2, outline-ch34:§3.2
- §3.3 OK — §3.3, outline-ch34:§3.3
- §3.4 OK — §3.4, outline-ch34:§3.4
- §3.5 OK — §3.5, outline-ch34:§3.5
- §3.6 OK — §3.6, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.7 OK — §3.7, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.8 OK — §3.8, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — §失败现场：, outline-ch34:§构件声明
- §小结 OK — §小结, §3.8, outline-ch34:§构件声明
- §术语 OK — §术语, §3.5, outline-ch34:§构件声明
- §4 OK — §4, §4.0, outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — §4.0, outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — §4.1, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OK — §4.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.3 OK — §4.3, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.4 OK — §4.4, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.5 OK — §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — §4.6, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §小结 OK — §小结, §4.6, outline-ch34:§构件声明
- §术语 OK — §术语, §4.5, outline-ch34:§构件声明

## Probes
- 跳读点: §4.4 的「形态 / 镜像被装到 / CPU 从哪个地址执行 / PC 相对取址的目标落在」三行表——查 riscv64 要不要加 delta 时直接跳到这张表，前面的 asm 注释可以略读。
- 结构判定: Ch3 可按 §3.1→§3.8 顺读，也可从 §3.0 的缩写表与 J1–J4 映射反查；Ch4 的 §4.5 状态表是主线收束点，§4.5.1 是交接与产物的补充。

SUBAGENT WORK END
