<!-- wf5 {"body_sha": "da112cb868c450d762d945c6fbaf44a83195e404123657d14292a882256b5083", "commit": "57fbafd6624bd3a18cf2125c0bea012254cfa19d", "dispatch": "ses_wf501bootbodych604editorbfb3af00b1e4", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r04-0c078215/artifact/body-ch6-015281d9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r04-0c078215/editor.prompt.md": 1.0}, "role": "editor", "round": "r04", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P3] §6.1 里程碑表 `step0 validate ok` 行 — 把 `kernel: v0`–`v4` 五个子步路标称作「那一行」，与同表上一行「五个子步路标，依次打出」不一致，读者会以为 v0–v4 只有一行。 — 最小修法：改成「那一组行」或「那几行」。
- [P3] §6.3 失败模式表 `bump 区间耗尽` 行 — `prepare_and_enter_kernel_image(N)` 里的 N 没有定义，读者无法按公式复算预算；同一函数在别处不带参数出现。 — 最小修法：写明 N 是什么（如 boot module 数或页数），或删去 `(N)` 只写函数名。
- [P3] §6.4 只用第三层一段 — 「GDB 断在切换之后的第一条指令上时，故障已经发生」自相矛盾：能断在该指令上说明它已被成功取到，取指故障会停在异常入口而不是该断点。 — 最小修法：改成「GDB 只能停在切换后的第一条指令或异常入口，给不出故障地址与访问类型」。

## Verdicts
- §6 OK — §6, outline-ch6:§Ch6 大纲, code:§Ch4. 衔接声明
- §6.1 OK — §6.1, outline-ch6:§6.1, code:§Ch1. 核心抽象
- §6.2 OK — §6.2, outline-ch6:§6.2, code:§Ch2. 四条不变量
- §6.3 OK — §6.3, outline-ch6:§6.3, code:§Ch2. 四条不变量
- §6.4 OK — §6.4, outline-ch6:§6.4, code:§Ch4. 衔接声明
- §6.5 OK — §6.5, outline-ch6:§6.5

## Probes
- 可删句: §6.4 围栏后的「预期：各脚本输出含判定标签或路标行……」与围栏首行 EXPECT 注释重复，删去不损信息。
- 结构判定: Ch6 章首段是使用说明、小结是现象→小节路由表，与本章结构判据一致。

SUBAGENT WORK END
