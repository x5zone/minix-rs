<!-- wf5 {"body_sha": "7aa8ed13887c246eec12f3f84a7f06bbccddd06b714ff41e93550db86267083c", "commit": "0b39e286668b3d5859ee4b167fe70c95ae97da9f", "dispatch": "ses_wf502highebodych510refereb4cc840a79bd", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r10-73186a64/artifact/body-ch5-6d72a1c3.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r10-73186a64/reference.prompt.md": 1.0}, "role": "reference", "round": "r10", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch5", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
（无）

## Verdicts
- §5 OK — 对照 §5.0、§5.1、§5.2、§5.3、§5.4、outline-ch5:§本质 / 大纲原则、code:§Ch2. 四条不变量
- §5.0 OK — 对照 §5.1、§5.2、§5.3、§5.4、outline-ch5:§5.1、outline-ch5:§5.2、outline-ch5:§5.3、outline-ch5:§5.4、code:§Ch2. 四条不变量
- §5.1 OK — 对照 outline-ch5:§5.1、outline-ch5:§5.4、code:§Ch2. 四条不变量、code:§Ch4. 衔接声明
- §5.2 OK — 对照 outline-ch5:§5.2、outline-ch5:§5.4、code:§Ch3. 决策清单、code:§Ch4. 衔接声明
- §5.3 OK — 对照 outline-ch5:§5.3、code:§Ch2. 四条不变量、code:§Ch4. 衔接声明
- §5.4 OK — 对照 outline-ch5:§Ch5 大纲（测试）、outline-ch5:§5.4、code:§Ch2. 四条不变量、code:§Ch3. 决策清单、code:§Ch4. 衔接声明
- §小结 OK — 对照 outline-ch5:§构件声明、outline-ch5:§5.4、§5.4
- §术语 OK — 对照 outline-ch5:§构件声明、§5.3、§5.4

## Probes
- 缺数字: §5.4 M1 行只写“同一常量”，没点名平移量符号 `_kern_offset`，读者按 M1 查不到该符号。
- 回读: §5.3 判据表 `pc_in_image` 仅写名字，边界 `[kern_phys_base, kern_phys_base + kern_size)` 需回源码 `kmain_verify` 确认。
- 缺失速查项: §5.2 L10 行只列必含的 4 个对象与排除的 `mpx.o`，完整 9 个对象的名单要回 §2.2A 查。
- 结构判定: 8 个位置齐全；§5.4 后 `失败现场` 与 `复算命令` 仍是 H4，作者已豁免，不重报。

SUBAGENT WORK END
