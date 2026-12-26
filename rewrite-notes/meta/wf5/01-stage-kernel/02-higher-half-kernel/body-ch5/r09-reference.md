<!-- wf5 {"body_sha": "a026ffeb44ccad23e63ce8c7acc7cb0c8b6181993878c7ec602cb590c161a931", "commit": "f748ef41a0d7c84a9855dc8814ec1a6ca6a1e84a", "dispatch": "ses_wf502highebodych509refere00cd1ad3da05", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r09-f87f006f/artifact/body-ch5-6d72a1c3.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r09-f87f006f/reference.prompt.md": 1.0}, "role": "reference", "round": "r09", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch5", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.2 — L9 行只写「= `bootface_common.rs` 的共享 `KERN_SIZE`」，期望值 `0x40_0000` 要到 §5.4 不可证项段才出现，按 L9 速查要跨节找数 — L9 行或表前说明补上（`0x40_0000`） — 依据: outline-ch5:§5.2
- [P3] §5.3 — 本节未就地写出真机门只证明该载体走到 `kmain`、不证明映射次序，读者要翻到 §5.4「失败现场」才拿到这条边界 — 在 §5.3 末尾补一句并指向 §5.4 失败现场 — 依据: outline-ch5:§5.3
- [P3] §术语 — 术语表未收章首段使用的「真机串口路标」，读者按词查表无条目，只能回 §5.3 从路标串反推 — 补「真机串口路标：启动链按阶段打印的串口路标串」一条 — 依据: outline-ch5:§构件声明

## Verdicts
- §5 OK — 对照 outline-ch5:§本质 / 大纲原则、code:§Ch2. 四条不变量
- §5.0 OK — 对照 outline-ch5:§Ch5 大纲（测试）、code:§Ch2. 四条不变量
- §5.1 OK — 对照 outline-ch5:§5.1、code:§Ch2. 四条不变量
- §5.2 OK — 对照 outline-ch5:§5.2、code:§Ch2. 四条不变量
- §5.3 OK — 对照 outline-ch5:§5.3、code:§Ch2. 四条不变量
- §5.4 OK — 对照 outline-ch5:§5.4、code:§Ch3. 决策清单
- §小结 OK — 对照 outline-ch5:§Ch5 大纲（测试）、outline-ch5:§构件声明
- §术语 OK — 对照 outline-ch5:§构件声明、outline-ch5:§Ch5 大纲（测试）

## Probes
- 缺数字: §5.2 L9 行未给共享 KERN_SIZE 的期望值 0x40_0000，数值只在 §5.4 不可证项段与脚本头注释出现
- 回读: §5.3 未就地写明「真机门只证明载体走到 kmain、不证明映射次序」，该边界只在 §5.4 失败现场出现
- 结构判定: §5.0–§5.4 顺序与大纲一致，章首段、小结、术语已是章级构件，标题可扫读
- 可删句: 未发现可整句删除且不损语义的句子

SUBAGENT WORK END
