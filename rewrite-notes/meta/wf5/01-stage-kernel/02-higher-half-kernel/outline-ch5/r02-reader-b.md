<!-- wf5 {"body_sha": "4b20849b2c329a2a15c9644fec0a45bea05c34946a82db6ea832686be1b2abef", "commit": "075422d64fd72a8edb8ecc610770f9233ed8f109", "dispatch": "ses_wf502higheoutline02reader70fb3cf3fc3f", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r02-5b2ce903/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P0] §5.3 真机门链 — 边界句「x86_64/aarch64 的 PC 不进 PASS 判定只打印 INFO」与 `kmain_verify` 不符：x86_64/aarch64 的 `pc_ok` 取 `pc_in_image`（PC 必须落在已装载镜像内）并参与 PASS 判定，且五项判据漏了 `sp_exact`（x86_64 为 `sp + 24 == kern_stack_top`，aarch64/riscv64 为 `sp == kern_stack_top`）这一失败形态。最小修法：改为「x86_64/aarch64 不要求 PC 在高半（低地址进入是预期值），但要求 PC 在镜像内；riscv64 要求 PC 在高半」，并把 `sp_exact` 补进失败形态与「学会什么」。依据: §5.3, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- [P2] §5.4 机制 → 需要证明什么（反向核对表） — `M1–M13` 在此才被定义，但 §5.2 已经引用 `M2/M10/M12`，且这套编号与 `02-design.v4` 的 M-1..M-11 决策编号不是同一套（该设计只有 11 项），读者无法判断 M 编号指机制还是决策。最小修法：在第一次引用前给出 M1–M13 的定义（或改用机制名），并让 M 编号全篇只有一个定义处。依据: §5.2, §5.4, code:§Ch3. 决策清单
- [P3] §5.1 宿主单测 — `test_compute_kernel_layout_from_mock_elf` 实际断言四个量（`kern_phys_base`、`kern_virt_base`、`kern_size`、`entry_point`），不是「三个量」。最小修法：改为「四个量」或直接列出量名。依据: §5.1

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — 依据: §本质 / 大纲原则, code:§Ch2. 四条不变量
- §本质 / 大纲原则 OK — 依据: §02-higher-half-kernel — Ch5 大纲, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §构件声明 OK — 依据: §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §5.1 OK — 依据: §Ch5 大纲（测试）, fact:fact#F4
- §5.3 OPEN — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §5.4 OPEN — 依据: §5.2, code:§Ch3. 决策清单
- §5.2 RESOLVED — F-cea3e94eda06 — "`os/kernel-image/src/gates.rs:bootface_layout_constants_are_pinned`、`os/kernel-image/src/gates.rs:bootface_bases_match_linker_scripts`"
- §Ch5 大纲（测试） RESOLVED — F-e3cda2f34923 — "各节按「讲什么 / 学会什么 / 代码锚点 / 教学要点」展开；§5.4 附 J1–J4 反向核对与已知边界。"

## Probes
- 盲重建: 只给本质与知识点清单时，我重建为「三层证据各证明什么 → 宿主单测 → 布局契约 L0–L10 → 真机门链 → J1–J4 反向核对与不可证项」，与实际 §5.1→§5.2→§5.3→§5.4 的节序一致。
- 依赖边: 实际检验 §5.1 → §5.4（J1 行引用宿主布局测试）、§5.2 → §5.4（J2 行引用 L5/L7/L9）、§5.3 → §5.4（J4 行引用 SP/FP 路标），三条都是先定义后使用。
- 盲重建分歧: §5.2/§5.4 的 M 编号（我不会在 §5.2 引用要到 §5.4 才定义的 M2/M10/M12）。
- 读者问句: §5.2 的 M2/M10/M12 是什么要到 §5.4 才知道；§5.3 的 PC 边界句与 `sp_exact` 需要按 `kmain_verify` 修正。
- 越界清单: 未发现 Ch5 之外的越界内容；§5.4 的 C 侧条目都只作为覆盖状态出现。
- 构件声明回读: 章首第一句给出章角色、小结理由可核对、四个术语各有存在理由、失败对照为「无」符合「只在 Ch3」。
- 回读: §5.2 的 L0–L10 编号骨架与 check-layout.sh 的断言编号一致（L0/L3b/L6a/L4/L5/L7/L9/L10 均可在脚本中对上）。

SUBAGENT WORK END
