<!-- wf5 {"body_sha": "1340d0627a686fa2815083e836b5f68f834850913fcb7c183add0a0083d1940d", "commit": "2c51fc461ee0a96d63b0749f8ad38402a5cac9b5", "dispatch": "ses_wf502highebodych508referef2daf3db98e6", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r08-b8efa809/artifact/body-ch5-0009a4fe.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r08-b8efa809/reference.prompt.md": 1.0}, "role": "reference", "round": "r08", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch5", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.3 — 表格按架构列出 `pc_in_image`/`pc_at_high` 等表达式，但正文只给出 x86_64 载体的 `main.rs` 路径，aarch64/riscv64 两份载体（大纲 §5.3 代码锚点）没有源码落点，按架构查实现只能猜目录 — 补上 `test-higher-half-aarch64/src/main.rs` 与 `test-higher-half-riscv64/src/main.rs` 两条路径（或各给一条锚点） — 依据: §5.3, outline-ch5:§5.3
- [P3] §5.4 — M10 的现有证据只写 `bootface_layout_constants_are_pinned`，而 §5.2 L9 行把 `bootface_bases_match_linker_scripts` 也列为钉住引导面常量的宿主测试，两处证据清单不一致 — 在 M10 行补上 `bootface_bases_match_linker_scripts`，与 L9 行对齐 — 依据: §5.4, §5.2

## Verdicts
- §5 OK — 对照 §5.0、§5.1、§5.2、§5.3、§5.4、§小结、§术语、outline-ch5:§本质 / 大纲原则
- §5.0 OK — 对照 §5.0、§5.2、§5.4、outline-ch5:§5.4
- §5.1 OK — 对照 §5.1、outline-ch5:§5.1、code:§Ch4. 衔接声明
- §5.2 OK — 对照 §5.2、outline-ch5:§5.2、code:§Ch4. 衔接声明
- §5.3 OK — 对照 §5.3、outline-ch5:§5.3、code:§Ch4. 衔接声明
- §5.4 OK — 对照 §5.4、§5.0、outline-ch5:§5.4、code:§Ch2. 四条不变量
- §小结 OK — 对照 §小结、§5.4、outline-ch5:§构件声明
- §术语 OK — 对照 §术语、outline-ch5:§构件声明、§5.3

## Probes
- 缺数字: §5.1 三族测试表未给每族计数（文件头 6、迭代器 13、段字段 4），读者无法直接核对合计 23。
- 回读: §5.4 M14 的「Step 2b/2c」与 §5.0 J3 的「Step 1→2→3」并读时要回 §4.3 才能确定哪些步骤落在哪条不变量。
- 可删句: §5.1 第 45 行的「上述测试覆盖若干对象，各自走的路径不同」只作过渡，删去不损失查表信息。
- 结构判定: 标题按 §5.0→§5.4→小结→术语排列，随机查 L/M 编号可在 §5.2/§5.4 直接命中，无需回读前章。

SUBAGENT WORK END
