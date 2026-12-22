<!-- wf5 {"body_sha": "169125b0a07eb241e7e4d19363099d5f3a8c866d2fecb5d53da8fe86665536b8", "commit": "bd959db93e68a35cbf0155889b1fab18911f4c2d", "dispatch": "ses_wf502highebodych311refere4f5c29e3ce17", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r11-1a97ccc1/artifact/body-ch34-c731d59a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r11-1a97ccc1/reference.prompt.md": 1.0}, "role": "reference", "round": "r11", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §3.3 — 栈顶访问器的代码摘录调用了 `derive_kern_stack_top(...)`，但这个函数在正文里从未点名、也没有锚点，读者无法从摘录跳到定义。 — 在访问器说明里补一句「`kern_stack_top` 委托给 `derive_kern_stack_top`」，并给 `[fn derive_kern_stack_top](os/libs/minix-boot/src/kernel_info.rs:fn derive_kern_stack_top)` 锚点。 — 依据: outline-ch34:§3.3
- [P3] §4.5 — 状态表「分页」行的依据列用 `establish_boot_dm`，它在本单元只出现这一次，既无定义也无锚点，读者按表查不到源码。 — 给 `[fn establish_boot_dm](os/kernel/src/dm_coverage.rs:fn establish_boot_dm)` 补锚点，或在本行括注一句它在活动根上建 Direct Map 覆盖。 — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照

## Verdicts
- §3 OK — 依据: outline-ch34:§本质 / 大纲原则, code:§Ch3. 决策清单
- §3.0 OK — 依据: outline-ch34:§本质 / 大纲原则
- §3.1 OK — 依据: outline-ch34:§3.1, fact:fact#F1
- §3.2 OK — 依据: outline-ch34:§3.2, fact:fact#F4
- §3.3 OK — 依据: outline-ch34:§3.3, fact:fact#F3
- §3.4 OK — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — 依据: outline-ch34:§3.5, fact:fact#F1
- §3.6 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.8 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — 依据: outline-ch34:§3.1, outline-ch34:§3.2
- §小结 OK — 依据: outline-ch34:§Ch3 大纲（Rust 设计决策）
- §术语 OK — 依据: outline-ch34:§Ch3 大纲（Rust 设计决策）
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.0 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1
- §4.2 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.4 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch4. 衔接声明
- §4.5 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F3
- §小结 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）
- §术语 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）

## Probes
- 缺数字: §3.0 缩写表没有 J1–J4 一行，而 §3.0 首段就用它们给全章分节，读者只能回读 §1.2 才知道四条不变量各是什么。
- 回读: §3.6 的 `AlreadyMapped` 两类错误与 §4.3 的「不比较物理地址与标志」措辞不同，要两处对读才能看出差别。
- 缺展开: §3.6 与 §4.5 的 `EBS` 都未展开、缩写表也未收，读者要靠同句的 `ExitBootServices` 才能对上。

SUBAGENT WORK END
