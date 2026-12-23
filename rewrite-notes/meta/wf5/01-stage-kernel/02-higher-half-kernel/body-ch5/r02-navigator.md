<!-- wf5 {"body_sha": "01131b8a5bcd865e8dad43e025a5a40b60c5085316d360347f5c65974b8f250d", "commit": "8871a089919289adbcf449008edd4ae0015a5078", "dispatch": "ses_wf502highebodych502naviga09a510291a45", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r02-9ccb8e55/artifact/body-ch5-3ae017fc.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r02-9ccb8e55/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.3 — `run_all.sh` 默认跑整套 QEMU 门，任一旁支失败即非零退出，括注「含三条」会让读者把无关失败误读成入口面失败 — 命令改用 `QEMU_TESTS_ONLY="test-higher-half test-higher-half-aarch64 test-higher-half-riscv64"`，或注明入口面只是整套门中的三条 — 依据: §5.3

## Verdicts
- §5 OK — outline-ch5:§本质 / 大纲原则
- §5.0 OK — §5, §5.1
- §5.1 RESOLVED — F-b52a691eacfc — "代表项按对象分组："
- §5.2 RESOLVED — F-971ae9e6e38a — "L0–L10 由 CI 的 `kernel-layout-assertions` 作业执行"
- §5.3 RESOLVED — F-f02cff9d0bed — "启动阶段的路标按顺序出现，缺哪条即卡在对应阶段"
- §5.4 RESOLVED — F-ba20ebf0020e — "不可证项与只能人工同步的边界："
- §小结 OK — §5, §5.4
- §术语 OK — §5.2, §5.3

## Probes
- 跳读点: §5.4 的 M1–M13 表 — 要查某条机制有没有能失败的断言，按「机制（正文位置）」列定位即可，不必回读 §5.1–§5.3。
- 结构判定: 失败现场与复算命令夹在 §5.4 与小结之间、无标题；篇幅短且紧邻小结，不构成跳读障碍。

SUBAGENT WORK END
