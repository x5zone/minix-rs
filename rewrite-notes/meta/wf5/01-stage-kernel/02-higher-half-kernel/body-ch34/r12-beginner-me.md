<!-- wf5 {"body_sha": "256e07e19422277753d66d489c941f8420edbf47a4088bb9f66dd13043af481b", "commit": "363bc228ee9656cf9e3cb60afbd00950b6017286", "dispatch": "ses_wf502highebodych312beginn9d0f46dd6959", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r12-7b1d6c65/artifact/body-ch34-59153fa2.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r12-7b1d6c65/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r12", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings

- [P3] §3.2 — `next()` 摘录把源码的 `let seg_end = match (…).checked_add(…) { Some(end) => end, None => return … }` 写成 `let Some(seg_end) = … else { … }`，摘录头只声明「注释有改写；省略号处为返回值构造」，按摘录对源码会对不上。 — 恢复源码的 `match` 形态，或在摘录头补一句「段越界返回按 let-else 等价改写」。 — 依据: §3.2
- [P3] §3.4 — 「注释见 `if size_bytes == 1 << 30` 段」指错：该分支在源码与摘录里都没有注释，注释 `A 1 GiB leaf blocks the finer install.` 在 2 MiB 分支。 — 改为「见下文 2 MiB 分支的注释」或删去括注。 — 依据: §3.4
- [P3] §3.5 — 标题「三档的判据与后果」下面的表有四行：错误档按回退是否受支持拆成两行，读者按「三档」数会对不上。 — 标题改为「各档的判据与后果」，或把两行错误合成一行。 — 依据: §3.5

## Verdicts

- §3 OK — 依据: §3.0, outline-ch34:§本质 / 大纲原则
- §3.0 OK — 依据: §3.0, outline-ch34:§本质 / 大纲原则
- §3.1 OK — 依据: outline-ch34:§3.1, code:§Ch3. 决策清单, fact:fact#F1
- §3.2 OK — 依据: outline-ch34:§3.2, fact:fact#F4
- §3.3 OK — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OK — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — 依据: outline-ch34:§3.5, code:§Ch2. 四条不变量
- §3.6 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.8 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §失败现场： OK — 依据: outline-ch34:§构件声明, §3.1
- §小结 OK — 依据: outline-ch34:§构件声明
- §术语 OK — 依据: outline-ch34:§构件声明
- §4 OK — 依据: §4.0, outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — 依据: §4.0
- §4.1 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, code:§Ch4. 衔接声明
- §4.2 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.4 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转
- §4.5 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F1, fact:fact#F3
- §小结 OK — 依据: outline-ch34:§构件声明
- §术语 OK — 依据: outline-ch34:§构件声明

## Probes

- 未读懂处: §3.4 理由（1）——「`A: BootArch` 一个 bound 就能取到……安装叶条目的实现」与同句「大页入口经 `HugePages` 另取」：分不清 `map_huge` 到底要不要额外的 `HugePages` bound。
- 结构判定: Ch3 每节走「C 侧的负担 → Rust 做法 → 取舍/反向推演」，Ch4 按装载、建根、校验、进入的调用序落地；失败对照留在 Ch3，符合大纲对两章的分工。
- 回读: §4.4 的 `delta` 三行表要连着上一段的 `la`/`jalr` 解释读第二遍，才分得清每行的「镜像被装到 / CPU 从哪执行 / 取址落在哪」。

SUBAGENT WORK END
