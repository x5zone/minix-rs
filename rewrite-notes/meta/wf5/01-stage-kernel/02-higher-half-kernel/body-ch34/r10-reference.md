<!-- wf5 {"body_sha": "757049c45df7cc4f2026218af0f58becada6aa50e981f209e33c4c03c99d383f", "commit": "666e363d96b1460afcddf59f5007173c80f6ef71", "dispatch": "ses_wf502highebodych310refere81819f109f63", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r10-dc36bde2/artifact/body-ch34-6d750c38.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r10-dc36bde2/reference.prompt.md": 1.0}, "role": "reference", "round": "r10", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §3.4 — `PDPT` 首次出现即直接使用（「1 GiB 分支先拒绝任何已存在的 PDPT 条目」），本段与 §3.0 缩写表都没有定义它，参考读者只能从上下文猜它是 1 GiB 叶所在的那级表。 — 首次出现处写成「PDPT（1 GiB 叶所在的页目录指针表）条目」，或直接换用「1 GiB 叶所在层」。
- [P3] §3.0 — 缩写表未收 `BootReport` 与 `KernelInfo`：两者在 §3.1 就出现（「合成的 `BootReport<'_>`」「`KernelInfo` 字段」），全章没有一句定义，后文 §4.5 才零散补充。 — 表里加两行：`BootReport` = 发送侧构造的启动信息借用视图（§4.5）；`KernelInfo` = 接收侧收存的唯一启动信息副本（§3.3/§4.5）。
- [P3] §4.1 — 「三份脚本的差异集中在五处」的清单没有 `AT` 表达式，紧接着的句子却把「`AT` 表达式」与基址并列成差异，读者按「五处」当清单会漏掉它。 — 把第一处写成「基址常量与 `AT` 表达式」，或把「五处」改为「六处」并单列一项。

## Verdicts
- §3 OK — 依据: outline-ch34:§本质 / 大纲原则, §3.0
- §3.0 OK — 依据: outline-ch34:§本质 / 大纲原则, §3
- §3.1 OK — 依据: outline-ch34:§3.1, fact:fact#F1, code:§Ch3. 决策清单
- §3.2 OK — 依据: outline-ch34:§3.2, fact:fact#F4, code:§Ch3. 决策清单
- §3.3 OK — 依据: outline-ch34:§3.3, fact:fact#F1, code:§Ch2. 四条不变量
- §3.4 OK — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — 依据: outline-ch34:§3.5, fact:fact#F1, code:§Ch2. 四条不变量
- §3.6 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量, §3.7
- §3.7 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch4. 衔接声明
- §3.8 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch4. 衔接声明
- §失败现场： OK — 依据: outline-ch34:§3.1, outline-ch34:§3.2
- §小结 OK — 依据: outline-ch34:§Ch3 大纲（Rust 设计决策）, §3.4, §3.5
- §术语 OK — 依据: outline-ch34:§Ch3 大纲（Rust 设计决策）, §3.0
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）, §4.0
- §4.0 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）, §3.0
- §4.1 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1, code:§Ch4. 衔接声明
- §4.2 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4, code:§Ch4. 衔接声明
- §4.3 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量, §3.6
- §4.4 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch4. 衔接声明, §3.7
- §4.5 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, code:§Ch4. 衔接声明, §3.8
- §4.6 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F2, fact:fact#F3
- §小结 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）, §4.5
- §术语 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）, §4.3

## Probes
- 缺数字: §3.5 的三档判据表只给三个物理基址与「约 4 MiB」，没有 `kern_virt_base`/`kern_phys_base`/`kern_size` 的当前三元组；要复算 2 MiB 整除得跳到 §4.5.1 的 grep 或 `readelf -lW`。
- 回读: §3.4 在 Step 编号定义（§3.6）之前就用了「Step 1」，§3.0 的速查表也没有 Step 一行，参考查法只能靠搜索。

SUBAGENT WORK END
