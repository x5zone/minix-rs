<!-- wf5 {"body_sha": "aedbc4fe00dc480a8e236df1e02201cb627220bf853d651232ed9c8ce4d4cc29", "commit": "b21f069ad17b0927ed91437a4397ce635c047856", "dispatch": "ses_wf502higheoutline08design16207ff6f7ca", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch34/r08-769111e3/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r08", "rules": "96a31eba71f10e3f", "unit": "outline-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §4.3/4.4 建根与成对跳转 — 「入口 SP/PC/FP 由 `kmain_verify` 验证」缺 QEMU 限定：`kmain_verify` 只在 `qemu_test` 特性下编译，生产构建没有这项验证，上游设计写的也是「QEMU `kmain_verify`」。 — 改为「QEMU 测试载体的 `kmain_verify` 验证入口 SP/PC/FP」，并把 `os/kernel/src/lib.rs:kmain_verify` 补进本节代码锚点。 — 依据: §4.3/4.4 建根与成对跳转, code:§Ch4. 衔接声明
- [P3] §3.6/3.7/3.8 映射与跳转契约 — `[ARCH: 最小恒等窗口 + supervisor-only，不继承 C 的 4 GiB 全铺与 USER/PWT/PCD]` 把设计/代码里的两条记录并成一条，漏了「仅登记设备窗口 DEVICE」与「跨镜像通路」两个限定。 — 拆成与 `os/arch/src/lib.rs` 同形的两条 `[ARCH: ...]`，或补齐这两个限定。 — 依据: §3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量

## Verdicts
- §02-higher-half-kernel — Ch3&&Ch4 大纲 OK — §02-higher-half-kernel, code:§Ch3. 决策清单, fact:fact#F1
- §本质 / 大纲原则 OK — §本质 / 大纲原则, code:§Ch2. 四条不变量
- §构件声明 OK — §构件声明, code:§Ch4. 衔接声明
- §Ch3 大纲（Rust 设计决策） OK — §Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单
- §3.1 OK — §3.1, code:§Ch3. 决策清单, fact:fact#F1
- §3.2 OK — §3.2, code:§Ch3. 决策清单, fact:fact#F4
- §3.3 OK — §3.3, code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- §3.4 OK — §3.4, code:§Ch3. 决策清单
- §3.5 OK — §3.5, code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- §3.6/3.7/3.8 映射与跳转契约 OK — §3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §Ch4 大纲（实现详解） OK — §Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.1/4.2 脚本落地与 ELF 摆放 OK — §4.1/4.2 脚本落地与 ELF 摆放, code:§Ch2. 四条不变量, fact:fact#F4
- §4.3/4.4 建根与成对跳转 OPEN — 依据: §4.3/4.4 建根与成对跳转, code:§Ch4. 衔接声明
- §4.5/4.6 完整路径与 C 对照 OK — §4.5/4.6 完整路径与 C 对照, fact:fact#F2, fact:fact#F3, code:§Ch4. 衔接声明

## Probes
- 未读懂处: 无；必读集与大纲锚点均能定位。
- 回读: §3.6/3.7/3.8 的 M-11 括注要读两遍才分清「窗口范围」与「PDE 标志」。
- 结构判定: `os/kernel/src/vm.rs` 的 `CrossSpaceResult` 注释把 §3.1 引作 Direct Map、`VmCopyContext` 注释引 §4.3b，与大纲节号可能不一致；属 navigator 视角，请核对。
- 最强风险: §4.3/4.4 的 resume 描述只列建根恢复与分配器换手，没列 Direct Map 覆盖与跳 kmain；仍认为可控，因为 J4 与 §4.5/4.6 的路径清单覆盖跳转，Direct Map 全机制归 07。

SUBAGENT WORK END
