<!-- wf5 {"body_sha": "6963cab57d914612f3ace1f76add4c0a9748799abcf8dc945ffd1de61b60620a", "commit": "9f6de40c0e22b4cb57b4bedc7326f0de4c0cd192", "dispatch": "ses_wf502highebodych320instrua2dbddf30e9e", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r20-d6d35596/artifact/body-ch34-d062103a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r20-d6d35596/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r20", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch34", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "d51b44baf4ec4d7d20b22545bdbe77a6f05cf17ca57b76d077483786ea03000b"}} -->
## Findings
- [P2] §3.1 — 大纲 §3.1 要求讲「三形态不合并为一份模板」的决策与否决理由（合并模板 + `build.rs --defsym` 会新增生成层，并须同步 `check-layout` 预期表与链接脚本测试），但本节取舍表与正文都没有出现这条决策，读者只看到三份脚本的现状，看不到为何不合并。 — 最小修法：在取舍表补一行「合并成一份模板 + `build.rs --defsym` | 否 | 新增生成层，须同步 `check-layout.sh` 预期表与链接脚本测试」，或补一段等价说明。 — 依据: outline-ch34:§3.1
- [P2] §3.6 — 两条交接约束只给结论与 `[ARCH]` 标签，缺大纲要求的理由：分配器换手一条只写 `resume` 的好处，没写单一 `init` 会断跨镜像游标；Step 1 一条把 C 的全铺 + `USER/PWT/PCD` 列为否决备选，却没写它掩盖野访问且无收益；设计章读者因此无法判断这两条为何成立。 — 最小修法：在该段分别补半句理由（「单一 `init` 会断跨镜像续游标」「C 的全铺 + `USER/PWT/PCD` 会掩盖窗口外的野访问且无收益」）。 — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- [P3] §4.3 — 「Step 1 的注释与循环行为按六条交代……第六条的分片规则」与下面实际 12 条顶层列表项不符：第六条是 `[ARCH: boot 最小恒等窗口…]`，分片规则在最后一条，读者按「第六条」找不到它。 — 最小修法：删去「六条/第六条」计数，改为「前两条是判据，其余是配套说明（末尾的分片规则 aarch64 与 riscv64 都适用）」，或把清单真正收成六条。 — 依据: outline-ch34:§4.3/4.4 建根与成对跳转
- [P3] §4.5 — 「架构 × 链」表的表注与紧接的段落重复同一句限定「通路的计数与换算以 01 篇 §3.6 为唯一权威，本节不另立计数」，同一限定在两处说两遍。 — 最小修法：删去表注或段落中的一处，只保留一处。 — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照
- [P3] §4.0 — 阅读基础补了 §3.4–§3.6，却漏了 §3.3 的栈顶派生；§4.4 的 `jump_to_kmain` 直接调用 `kinfo.kern_stack_top()`，§4.5 状态表的栈指针也按它计算，按清单跳读的读者会在 §4.4 缺这一前提。 — 最小修法：在阅读基础补一条「§3.3：栈顶由 `kern_virt_base + kern_size` 派生」。 — 依据: outline-ch34:§4.3/4.4 建根与成对跳转

## Verdicts
- §3 OK — 依据: outline-ch34:§Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单
- §3.0 OK — 依据: outline-ch34:§构件声明, code:§Ch1. 核心抽象
- §3.1 OPEN — 依据: outline-ch34:§3.1
- §3.2 OK — 依据: outline-ch34:§3.2, fact:fact#F4
- §3.3 OK — 依据: outline-ch34:§3.3, code:§Ch3. 决策清单
- §3.4 OK — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — 依据: outline-ch34:§3.5, fact:fact#F1
- §3.6 OPEN — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.7 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单
- §3.8 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — 依据: outline-ch34:§构件声明, §3.1
- §小结 OK — 依据: outline-ch34:§构件声明, §3
- §术语 OK — 依据: outline-ch34:§构件声明, §3
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.0 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.1 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1
- §4.2 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch3. 决策清单
- §4.4 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch3. 决策清单
- §4.5 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, §3.6/3.7/3.8
- §4.6 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F3
- §小结 OK — 依据: outline-ch34:§构件声明, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §术语 OK — 依据: outline-ch34:§构件声明, outline-ch34:§Ch4 大纲（实现详解）

## Probes
- 未落地前置: §4.4 的 `jump_to_kmain` 调用 `kinfo.kern_stack_top()`，但 §4.0 的阅读基础未列 §3.3 的栈顶派生。
- 结构判定: Ch3 八节按「链接→解析→栈顶→大页→跨距→建根→跳转→接收」递进，Ch4 按「脚本→解析→建根→跳转→全路径→C 对照」递进，节序成立。
- 可删句: §4.5.1 表注与紧接段落重复「通路计数以 01 篇 §3.6 为唯一权威，本节不另立计数」。
- 回读: §4.3 Step 1 清单开头「按六条交代」与后面 12 条列表项对不上，需要回读定位「第六条」。

SUBAGENT WORK END
