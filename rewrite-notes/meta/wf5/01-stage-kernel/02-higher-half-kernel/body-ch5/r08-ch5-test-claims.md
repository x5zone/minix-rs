<!-- wf5 {"body_sha": "1d334f7a4f2d171dfe35e78124d9dfd1f4b7c5440f2afaa0b99920ce5cc7f265", "commit": "2c51fc461ee0a96d63b0749f8ad38402a5cac9b5", "dispatch": "ses_wf502highebodych508ch5te93eebdfdf470", "reads": {"prompt/briefs/ch5-test-claims.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r08-b8efa809/artifact/body-ch5-0009a4fe.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r08-b8efa809/ch5-test-claims.prompt.md": 1.0}, "role": "ch5-test-claims", "round": "r08", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch5", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.1 — 迭代器行为行的「证明什么」只列四类 `Err` 变体，漏了同族 `test_segment_iter_empty_image` 断言的 `TooShort` — 在该格补上「空镜像返回 `TooShort`」（或把 `TooShort` 并入枚举） — 依据: outline-ch5:§5.1、§5.1
- [P3] §5.4 — M10 的现有证据把「各自引导面常量」只归给 `bootface_layout_constants_are_pinned`，而 riscv64 的 `KERN_PHYS_BASE`/`KERN_VIRT_BASE` 实际由 `bootface_bases_match_linker_scripts` 对账（§5.2 L9 已列两者） — 在 M10 证据格补上 `bootface_bases_match_linker_scripts`（或限定为 `KERN_SIZE` 与链接期上界） — 依据: outline-ch5:§5.4、§5.4、§5.2

## Verdicts
- §5 OK — 对照 §5. 测试、outline-ch5:§5.1、outline-ch5:§5.2、outline-ch5:§5.3、outline-ch5:§5.4、code:§Ch2. 四条不变量
- §5.0 OK — 对照 §5.0、§5.4、outline-ch5:§5.4、code:§Ch2. 四条不变量
- §5.1 OK — 对照 §5.1、outline-ch5:§5.1、code:§Ch2. 四条不变量
- §5.2 OK — 对照 §5.2、outline-ch5:§5.2、code:§Ch2. 四条不变量、code:§Ch4. 衔接声明
- §5.3 OK — 对照 §5.3、outline-ch5:§5.3、code:§Ch2. 四条不变量、code:§Ch4. 衔接声明
- §5.4 OK — 对照 §5.4、§5.0、outline-ch5:§5.4、code:§Ch2. 四条不变量、code:§Ch3. 决策清单
- §小结 OK — 对照 §小结、§5.4、outline-ch5:§5.4、code:§Ch2. 四条不变量
- §术语 OK — 对照 §术语、§5.3、§5.4、outline-ch5:§构件声明

## Probes
- 未读懂处: 无；L0–L10、J1–J4、M1–M14 与入口面在章内均有定义
- 可删句: 未发现必须删除的句子；两处 P3 为表格证据格的补全
- 回读: 无；五项判据表按判据逐行可查，24 字节拆项已说明
- 结构判定: 宿主测试、布局契约、真机门链三层与 §5.4 反向核对表分工清楚
- 测试主张: 已复核 minix-elf 23 项、loader 47 项、check-layout.sh L0–L10 与 kmain_verify 五项判据的断言落点

SUBAGENT WORK END
