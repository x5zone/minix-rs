<!-- wf5 {"body_sha": "9728059af720c58301ab0e8fe068fcae16a8ef421a08f2356c4a26db6f8488cd", "commit": "3657f58dbfc898e440f44ecf64c252bbca8760ed", "dispatch": "ses_wf502higheoutline10reader429a59d503cd", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r10-e2cc353c/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r10", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P2] §5.4 — J3 行写「只有代码审查与链尾真机路标（没有独立断言，不能单独证）」，但宿主 `os/kernel/src/lib.rs:test_boot_flow_identity_and_kernel_map` 独立断言了 Step1 恒等映射、Step2 内核高半映射与 Step3 根页记录，`bootstrap_root_installs_step2c_device_windows_as_device` 还钉住 Step2c，而 design 的 J3 判据正是这些步骤。 — 最小修法：改为「部分可证：映射步骤有宿主断言（点名上述测试）；进入次序只有代码审查与链尾真机路标」，§5.3 边界的同句一并改。 — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- [P3] §5.2 — 学会什么写「L10 查 C 段归属且仅 x86_64」，与本节标题及讲什么的「L10 仅 x86_64 或 all 输出」不一致，读者会以为 CI 的 `all` 运行不执行 L10。 — 最小修法：改为「L10 查 C 段归属（仅 x86_64 或 all 输出）」。 — 依据: code:§Ch4. 衔接声明
- [P3] §5.3 — 教学要点「riscv64 的低地址入口通路必在高半」字面自相矛盾：低地址入口怎么会落在高半。 — 最小修法：改为「riscv64 虽从低地址入口，但经 delta 补偿后必须落在高半」。 — 依据: code:§Ch2. 四条不变量

## Verdicts

- §02-higher-half-kernel — Ch5 大纲 OK — 依据: §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — 依据: §02-higher-half-kernel — Ch5 大纲, code:§Ch2. 四条不变量
- §构件声明 OK — 依据: §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §Ch5 大纲（测试） OK — 依据: §02-higher-half-kernel — Ch5 大纲, code:§Ch4. 衔接声明
- §5.1 OK — 依据: fact:fact#F4, code:§Ch2. 四条不变量
- §5.2 OK — 依据: code:§Ch4. 衔接声明, code:§Ch2. 四条不变量
- §5.3 OK — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §5.4 OPEN — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明

## Probes

- 我重建的结构: 先三层证据（宿主单测 → 布局契约 L0–L10 → 真机门链），再把 J1–J4 逐条映射到各层并标出可证/不可证，最后登记门链边界。
- 盲重建分歧: 无；实际检验的依赖边为 §5.2 → §5.4（J2 行引用 L5/L7/L9/L10）与 §5.3 → §5.4（J4 行引用 SP/PC/FP 路标），两处依赖都在使用前给出。
- 节序对比: §5.1 / §5.2 / §5.3 / §5.4 的实际位置等于依赖图要求的位置，无分叉，无依赖倒置。
- 大纲读者问句: §5.1 读完想知道「哪一步只由真机证明」→ §5.3；§5.2 读完想知道「Ln 的证据行在哪」→ §5.4；§5.3 读完想知道「J3 能不能单独证」→ §5.4；§5.4 回查 L 编号 → §5.2。均有前向指路，未发现使用后才给的依赖。
- 本章越界: 无；大纲只覆盖 Ch5 的测试证据与边界，未写 Ch6/Ch7，也未引用正文或其他章大纲。
- 结构判定: 节序 SOUND；§5.4 的证据分类有一处 P2（J3），§5.2/§5.3 各一处 P3 措辞。

SUBAGENT WORK END
