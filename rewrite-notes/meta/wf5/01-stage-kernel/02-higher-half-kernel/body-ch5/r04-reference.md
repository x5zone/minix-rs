<!-- wf5 {"body_sha": "261c82002cab0c9ddc5de3d705722d68e3887bfc1de3d1387752e3aec79b517c", "commit": "85c2699d5b3690c3ba70b0cfa83bf093abe4bb62", "dispatch": "ses_wf502highebodych504refere27a3a24d2c9a", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r04-0e227b5d/artifact/body-ch5-ccf9d86b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r04-0e227b5d/reference.prompt.md": 1.0}, "role": "reference", "round": "r04", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.0 — J2 行的「测试」列只列 §5.4 的 M2/M10/M12，而 §5.4 的 J2 行对应 M2/M4/M10/M12，从 §5.0 顺查会漏掉 M4。 — §5.0 的 J2 行补上 M4；若 M4 不属于 J2，则在 §5.4 的 J2 行去掉它并说明归属。 — 依据: §5.0, §5.4
- [P3] §5.4 — 两张表都有「覆盖状态」列却用两套词（J 表「可证/部分可证」、M 表「已覆盖/部分覆盖」），交叉对照时要回读猜它们是否同义。 — 统一成一套词，或在 J 表前加一句「可证 = 已覆盖，部分可证 = 部分覆盖」。 — 依据: §5.4, outline-ch5:§5.4

## Verdicts
- §5 OK — §5, §5. 测试
- §5.0 OK — §5.0
- §5.1 OK — §5.1, outline-ch5:§5.1
- §5.2 OK — §5.2, outline-ch5:§5.2
- §5.3 RESOLVED — F-07cc4f4e80d0 — "单条复跑：`os/qemu-tests/run_qemu.sh x86_64 <test_efi_path>`（路径见 `os/qemu-tests/README.md`）"
- §5.4 OK — §5.4, outline-ch5:§5.4
- §小结 OK — §小结
- §术语 OK — §术语

## Probes
- 缺数字: §5.2 的 L 表只写每条断言检查什么，没有失败输出；按 L 编号排错时查不到对应失败串。
- 回读: §5.3 的 `kern_stack_top` 要回 §3.3 的算式，本章只给结果不给算式。
- 回读: §5.4 的 M11/M13 机制列又指回 §4.4/§4.5，读一页要前后翻两次。
- 可删句: §5.0 J2 行「主要证据」列的「见测试列；M10/M12」与「测试」列重复，没有新增信息。
- 结构判定: §5.1 的两张表可按测试名定位到 crate；§5.4 的 M 表可按编号定位正文节；§5.3 的五项判据可按失败串反查。

SUBAGENT WORK END
