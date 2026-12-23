<!-- wf5 {"body_sha": "33438d1bf06e48f6080417a5959a55bebefe8e935d0c010d0d39a3d5b84600c0", "commit": "85c2699d5b3690c3ba70b0cfa83bf093abe4bb62", "dispatch": "ses_wf502highebodych504instruc17b9b2261fc", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r04-0e227b5d/artifact/body-ch5-ccf9d86b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r04-0e227b5d/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r04", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P2] §5.4 — J 表 J4 行把覆盖状态写成「可证」，与大纲的「部分可证」以及同节边界段（「Mock 只验签名」「`-> !` 的时序不可观察」）相抵，读者会把换栈与跳转当成已全部证明。最小修法：改为「部分可证（三架构 SP/PC/FP 与栈形可证；`-> !` 时序与 Mock 签名见边界）」。依据: outline-ch5:§5.4、§5.4
- [P3] §5.0 — J 表 J2 行的「主要证据」只写「见测试列；M10/M12」，重复了「测试」列，没有指出可查的证据落点；同列其余三行都给了具体去处。最小修法：写成具体证据（如「L5/L9 的跨距断言；M12 由 CI 作业执行」），或删去重复的 M10/M12。依据: §5.0
- [P3] §5.1 — 「文件头五道校验」一族列了 6 个测试（含 `test_parse_ehdr_valid`），「证明什么」却只写「每种畸形输入各返回对应的 `ElfError` 变体」，合法输入的对照没有交代。最小修法：补一句「合法 ELF 通过五道校验即接受」，或把族名改成「文件头解析（含合法对照）」。依据: §5.1

## Verdicts
- §5 OK — 对照: outline-ch5:§本质 / 大纲原则、outline-ch5:§构件声明
- §5.0 OK — 对照: outline-ch5:§Ch5 大纲（测试）
- §5.1 OK — 对照: outline-ch5:§5.1
- §5.2 OK — 对照: outline-ch5:§5.2
- §5.3 RESOLVED — F-f618b0694097 — "三架构的捕获语义相同：在函数序言改动栈指针前抓下 FP、PC、SP 交给 `kmain_verify`"
- §5.4 OPEN — 依据: outline-ch5:§5.4
- §小结 OK — 对照: outline-ch5:§构件声明
- §术语 OK — 对照: outline-ch5:§构件声明

## Probes
- 未落地前置: 无；§5.0 已列出第 4 章完整启动路径与 cargo test 两项基础
- 结构判定: 小节序 5.0→5.1→5.2→5.3→5.4→小结→术语与大纲一致，无悬空概念
- 工作记忆: J/L/M 三套编号各自有定义并相互指路，负荷集中在 §5.4 的两张表

SUBAGENT WORK END
