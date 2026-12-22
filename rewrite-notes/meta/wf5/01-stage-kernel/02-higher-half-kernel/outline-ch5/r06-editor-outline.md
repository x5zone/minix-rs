<!-- wf5 {"body_sha": "6fe92a294b573c341525bb28533b3ba6b32f05cf1084230f86bec66f7155826d", "commit": "9df131098b8b7300931aa29c53f25328ea7bce8e", "dispatch": "ses_wf502higheoutline06editoraa2d40d440ac", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r06-03a8680d/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r06", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §5.3 — 代码锚点只覆盖 x86_64 载体的 `main`、trait 签名测试与 `kmain_verify`，而本质声称「三份测试内核都按三架构同判」、讲什么要教「读串口路标反推启动阶段」，aarch64/riscv64 载体（后者的入口是 `rust_main`）与路标发出点都没有锚点，读者无法核对三架构是否同判、阶段顺序从哪来。最小修法：补 `test-higher-half-aarch64/src/main.rs:main`、`test-higher-half-riscv64/src/main.rs:rust_main`，并补 `os/kernel/src/lib.rs:kmain`（裸函数抓取点）与 `os/kernel/src/lib.rs:boot_validate_and_prepare` / `build_bootstrap_root_and_enable`（路标发出点）。依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- [P2] §5.4 — 不可证项把「run_all.sh 不调用 check-layout.sh」写成布局断言没有执行者，但 design Ch4 明说该脚本由 CI 的 kernel-layout-assertions 腿执行（`check-layout.sh all`），并以该 CI 腿为证据口径；大纲只留否定半句，读者会以为 L0–L10 从未运行。最小修法：写成「本地 run_all.sh 不调用，由 CI 的 kernel-layout-assertions 腿执行」，并从不可证项移到门链边界。依据: code:§Ch4. 衔接声明

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — 对照: code:§Ch2. 四条不变量, fact:pre
- §本质 / 大纲原则 OK — 对照: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §构件声明 OK — 对照: code:§Ch1. 核心抽象, fact:pre
- §Ch5 大纲（测试） OK — 对照: fact:fact#F4, code:§Ch2. 四条不变量
- §5.1 OK — 对照: fact:fact#F4, code:§Ch2. 四条不变量
- §5.2 OK — 对照: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §5.3 OPEN — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §5.4 OPEN — 依据: code:§Ch4. 衔接声明

## Probes
- 结构冗余: §5.1 边界（32 位 `PageSize::None`、`p_paddr` 物理写入）与 §5.3 边界（J3 无独立断言）在 §5.4 的不可证项里再次出现；同一结论在三节各写一遍。
- 结构风险: §5.4 同时承担 J1–J4 映射、四列表头、M1–M13 编号与不可证项清单，是本章最强的结构风险；但表头、一行示例与逐行核对问句让教学要点仍可执行，故不构成 H1。
- 未读懂处: §5.4 的 M1–M13 只点名 M1/M3/M7/M9/M11，其余行写「具体行见正文 §5.4」，大纲内没有机制清单可核对。

SUBAGENT WORK END
