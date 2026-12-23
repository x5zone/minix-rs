<!-- wf5 {"body_sha": "48b715a82055be7825a0b220c596156d14921637a29068dbc27769c52067dfb9", "commit": "85c2699d5b3690c3ba70b0cfa83bf093abe4bb62", "dispatch": "ses_wf502highebodych504beginn419db56505cd", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r04-0e227b5d/artifact/body-ch5-ccf9d86b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r04-0e227b5d/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r04", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P2] §5.4 J 表 J4 行「覆盖状态」列 — J4 标「可证（三架构载体验证）」，与同节的不可证项「Mock 只验签名」「`-> !` 的时序不可观察」以及大纲的「J4 …（部分可证）」矛盾，初学者会以为换栈与跳转已经全部有断言。 — 最小修法：改为「部分可证（SP/PC/FP 可证；Mock 只验签名、`-> !` 时序不可观察）」。 — 依据: outline-ch5:§5.4, code:§Ch3. 决策清单
- [P3] §5.4 J 表 J2 行「对应机制行」列 — J2 列了 M4，而 §5.0 的 J2 行只列 M2/M10/M12，同一映射两处不一致（Ch1 的 J2 含初始栈落点，M4 属 J2）。 — 最小修法：在 §5.0 的 J2 行补上 M4。
- [P3] §5.3 PC 判据段 — 「源码只在失败时打印对应 FAIL 行，没有其他信息输出」不实：`kmain_verify` 在断言前无条件打印 arch、SP/PC/FP 与 kern_virt_base，通过时还打印 PASS 行。 — 最小修法：改为「源码在断言前打印捕获的 SP/PC/FP 与 kern_virt_base；这两类失败各打印对应 FAIL 行，都会使 PASS 不成立」。

## Verdicts
- §5 OK — 对照 outline-ch5:§本质 / 大纲原则、code:§Ch2. 四条不变量
- §5.0 RESOLVED — F-d310d1c35983 — "建根、开分页，再建 DM，然后跳高半"
- §5.1 OK — 对照 outline-ch5:§5.1、code:§Ch4. 衔接声明
- §5.2 OK — 对照 outline-ch5:§5.2、code:§Ch2. 四条不变量
- §5.3 OK — 对照 outline-ch5:§5.3、code:§Ch4. 衔接声明
- §5.4 OPEN — 依据: outline-ch5:§5.4, code:§Ch3. 决策清单
- §小结 OK — 对照 §5.4、outline-ch5:§5.4
- §术语 OK — 对照 §5.2、§5.4

## Probes
- 未读懂处: §5.2 L7 行「（不检查自顶向下方向）」——脚本实际断言 st − sb = 0x10000 且栈符号两端都在末段内，符号上的上高下低是查了的；我不确定这里说的「方向」是指运行期压栈方向还是符号高低关系。
- 结构判定: §5.3 从判据表到 24 字节来历、PC 判据、捕获寄存器、载体 BootReport、运行方式逐层展开，一路可读，没有需要回读才能接上的断点。
- 回读: §5.1 第一张表「文件头五道校验」一行列了六个测试名，我回读一次才确认 test_parse_ehdr_valid 也归在这族（五道拒绝加一个有效样例）。

SUBAGENT WORK END
