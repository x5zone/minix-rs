<!-- wf5 {"body_sha": "f1b01356e4fddf88d69f7572b12bf06948fe71091766a5809f0b922e81b71c81", "commit": "5baadffc8bd453b6a0a202a20f2eed9727804975", "dispatch": "ses_wf502highebodych503beginn18802e56d411", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r03-5af16f27/artifact/body-ch5-3ae017fc.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r03-5af16f27/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r03", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P2] §5.0 J3 行 — 「`enable()` 前建根、建 DM」会被读成 Direct Map 也在开分页之前，而同行的 §4.3 Step 1→2→3 与第 4 章的顺序都是 Step 3 开分页、Step 4 建 DM，初学者会记错次序。最小修法：改为「建根、开分页，再建 DM，然后跳高半」。依据: code:§Ch2. 四条不变量
- [P2] §5.3 五项判据表 `sp_exact` 行 — 共同语义写「入口 SP 等于派生 `kern_stack_top`」，同行 x86_64 表达式却是 `sp + 24 == kern_stack_top`，读者会以为两值应当相等、看不懂 24 的来历。最小修法：共同语义改为「入口 SP 落在派生栈顶按 ABI 规定的位置」，并注明 24 = `push 0` + `sub rsp,8` + `call` 压入的返回地址。依据: outline-ch5:§5.3
- [P3] §5.3 「测试载体的 `BootReport<'_>` 是合成的」一句 — 外层括注里再套「（镜像窗口按 2 MiB 取整后的跨度）」，要回读才能分出「各载体同形、取值按架构」与「x86_64 示例」两层。最小修法：拆成两句，先总述，再单列 x86_64 的三个字段。依据: outline-ch5:§5.3
- [P3] §5.4 末尾（`---` 之后）的「失败现场如下」与「可用以下命令复算」块 — 没有小节标题，「失败现场」也无前指，读者不知道它们属于 §5.4 还是章级收尾。最小修法：去掉分隔线并加一句承接（如「以 J3 为例，失败现场如下」），或给两段一个 H3 标题。

## Verdicts
- §5 OK — 对照: §5. 测试、outline-ch5:§本质 / 大纲原则
- §5.0 OPEN — 依据: code:§Ch2. 四条不变量
- §5.1 OK — 对照: outline-ch5:§5.1、§5. 测试
- §5.2 OK — 对照: outline-ch5:§5.2、code:§Ch2. 四条不变量
- §5.3 OPEN — 依据: outline-ch5:§5.3
- §5.4 OK — 对照: outline-ch5:§5.4、code:§Ch2. 四条不变量
- §小结 OK — 对照: §小结、outline-ch5:§构件声明
- §术语 OK — 对照: §术语、outline-ch5:§构件声明

## Probes
- 未读懂处: §5.3 sp_exact 行——共同语义说等于栈顶，x86 表达式却是 sp + 24 == kern_stack_top，24 的来历表内没有解释。
- 回读: §5.3 BootReport 句的嵌套括注要读两遍才分清「各载体同形」与「x86_64 取值示例」。
- 结构判定: §5.4 与 §小结之间的失败现场/复算命令块没有标题，既像章级收尾又挂在 §5.4 下。

SUBAGENT WORK END
