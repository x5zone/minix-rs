<!-- wf5 {"body_sha": "50fc223caec6b8b4f1cc7af52883d84f59c6190e879044060d980b269bd833f6", "commit": "3f3e2e21d595a394b3aa95d0352ea196ed9259bc", "dispatch": "ses_wf501bootbodych502ch5tebaba4383cf74", "reads": {"prompt/briefs/ch5-test-claims.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r02-741fb4d3/artifact/body-ch5-19a2b48a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r02-741fb4d3/ch5-test-claims.prompt.md": 1.0}, "role": "ch5-test-claims", "round": "r02", "rules": "cfea16e1578182cf", "unit": "body-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch5": "abc999355b749c5895b4c365636b656bf503039fed385f03d3a2f8fc76e11d66"}} -->
## Findings
- [P3] §5.5 — 「已关闭」行的实例「上两例关闭后的状态」在新增「仅静态可证」一行后指代漂移：紧邻两行已变成「已证明不可测」「仅静态可证」，而正文说的迁移例是 hello-boot 与切页表入口两例。最小修法：改为「上表迁移例关闭后的状态」或「上三例关闭后的状态」。

## Verdicts
- §5 OK — 对照 outline-ch5:§本质 / 大纲原则、outline-ch5:§构件声明、code:§Ch2. 四条不变量；章首段把证据边界作为本章独立结论给出，与大纲一致。
- §5.1 OK — 对照 outline-ch5:§5.1、code:§Ch2. 四条不变量；十五行证据逐一定位到 os/ 下的测试函数，函数体内有真实断言，行为与「不证明什么」两列与实测相符。
- §5.2 OK — 对照 outline-ch5:§5.2、code:§Ch1. 核心抽象；三层证据分工成立，两个 source-order pin 均真实存在并断言次序。
- §5.4 OK — 对照 outline-ch5:§5.4；run_all.sh 的四种测试内核、两个 bootmarks 脚本与 riscv U-Boot 六标记判据逐一核实。
- §5.6 OK — 对照 outline-ch5:§5.6；三类反例成立，正例对照 pairing_audit_detects_an_injected_violation 真实存在且断言捕获注入的违规。
- §5.5 RESOLVED — F-0567aa1d3f18 — "“仅静态可证”是另一类结论：不要求编造不可稳定合成的负例，关闭证据是 fail-closed 分支与代码审阅，或编译期布局断言，且不冒充真机门"
- §5.3 RESOLVED — F-d982b43f8c80 — "保留区走 `records_cover_mixed`（按种类按页外扩），现有用例没有把一条保留记录改成非物理域再断言 `ReservedSpanWithoutSource`"

## Probes
- 覆盖核查: §5.1 十五行测试名全部在 os/ 下定位到函数体，逐行读到断言与失败条件。
- 缺口复核: §5.5 四态表与设计 Ch4 的 halt 臂、bump 池重叠臂登记一致。
- 未读懂处: 无。

SUBAGENT WORK END
