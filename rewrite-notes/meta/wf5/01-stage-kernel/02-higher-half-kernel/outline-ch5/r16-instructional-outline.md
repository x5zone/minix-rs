<!-- wf5 {"body_sha": "7a4be7eb5635794df388128955d5fe9f38c5293503ec1929bad5e26a9951400c", "commit": "76016cea1fccc4dc152ed3a652236ce53a66f0a1", "dispatch": "ses_wf502higheoutline16instrude6737c01bee", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r16-944fbabb/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r16", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch5", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §5.1 — 「学会什么」要求读者回答「这条单测失败时哪条不变量被破坏」，但本节列出的解析器与装载器单测（如 `test_parse_ehdr_bad_magic`、`test_segment_iter_filesz_exceeds_memsz_is_err`、`test_bss_region_is_zeroed_after_load`）失败时破坏的是解析/装载契约，不属于 J1–J4 中任一条；所给示例答案「装载清零语义破坏」也不使用 J1–J4 编号，读者无法按本章的不变量词汇回答这个检查问法 — 最小修法：把问法改为「这条单测守住哪条镜像语义：J1–J4 不变量，还是解析/装载契约（为 J1–J4 提供前提）」，并给示例标明归类 — 依据: §本质 / 大纲原则, code:§Ch2. 四条不变量
- [P2] §5.2 — 「讲什么／学会什么／教学要点」把「失败时哪层证据先红」与具体失败链「链接期 ASSERT → L5 红 → 真机落进 `NoKernelPageSize`」作为核心学习结果，但本节代码锚点只有两个 gates 常量对账测试与 `check-layout.sh`；gates 测试只解链接脚本的上界 `ASSERT`（不解 2 MiB 对齐 `ASSERT`），两个锚点都不涉及 `plan_kernel_mapping`/`NoKernelPageSize`，读者无法据锚点核对定位顺序 — 最小修法：补 2 MiB 对齐 `ASSERT` 的 `.ld` 锚点，并补 `os/kernel/src/boot_policy.rs` 的 `plan_kernel_mapping` 或宿主负例 `fails_when_fallback_is_supported_but_the_layout_is_unaligned` — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — 依据: §本质 / 大纲原则, code:§Ch2. 四条不变量, fact:fact#F1
- §本质 / 大纲原则 OK — 依据: code:§Ch2. 四条不变量, fact:fact#F3, fact:fact#F4
- §构件声明 OK — 依据: §本质 / 大纲原则, code:§Ch2. 四条不变量
- §Ch5 大纲（测试） OK — 依据: §5.1, §5.2, §5.3, §5.4
- §5.1 OPEN — 依据: §本质 / 大纲原则, code:§Ch2. 四条不变量
- §5.2 OPEN — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §5.3 OK — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明, fact:fact#F3
- §5.4 OK — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明, fact:fact#F1

## Probes
- 前置缺口: §5.2 的失败链「链接期 ASSERT → L5 红 → plan_kernel_mapping 落进 NoKernelPageSize」在代码锚点里没有落点，正文写作前需补 `.ld` 与 `os/kernel/src/boot_policy.rs` 的定位。
- 最强结构风险: §5.4 反向核对表把 J1–J4 汇总与机制 M1–M13 逐行表压在同一节，读者工作记忆负荷最高；但 §5.2 的 L0–L10 清单与 §5.3 的入口面判据已按证据层建立依赖，故结构仍成立。
- 三架构核对: §5.2 的 L9 三架构同判、§5.3 的 SP/PC/FP 判据逐架构表达式与「实现各异、语义同一」一致。
- 章末掌握物: §5.4「学会什么」要求带走 J1–J4 → 证据层 → 可证/不可证 对照表，产物可检查。
- 依赖边: §5.1 宿主单测 → §5.2 布局契约 → §5.3 真机门链 → §5.4 反向核对；后节只回指前节概念，未见概念被颠倒引用。

SUBAGENT WORK END
