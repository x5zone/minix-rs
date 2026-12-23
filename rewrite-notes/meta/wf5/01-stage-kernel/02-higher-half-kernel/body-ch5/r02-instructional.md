<!-- wf5 {"body_sha": "61a07221e061d45cad0dcf55c9653885dfe6b95b372d59652343b658324a9954", "commit": "8871a089919289adbcf449008edd4ae0015a5078", "dispatch": "ses_wf502highebodych502instruf72544b39214", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r02-9ccb8e55/artifact/body-ch5-3ae017fc.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r02-9ccb8e55/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.3 — 判据表用到的 `kern_high` 与后文的 `INFO` 在本章都没有定义或解释，读者对不上具体对象。 — 最小修法：表前补一句「`kern_high` 即 `kern_virt_base`」，并把 INFO 一句改成「源码只在失败时打印 FAIL 行」或删除。 依据: §5.3
- [P3] §5.4 — M8 的现有证据只点了 riscv64 的 `pc_at_high`，漏掉 x86_64/aarch64 同样进入 PASS 的 `pc_in_image`，与 §5.3「五项判据共同进入 PASS 条件」不一致。 — 最小修法：改为「PC 判据三架构都进 PASS：x86_64/aarch64 用 `pc_in_image`，riscv64 用 `pc_at_high`」。 依据: §5.3, §5.4

## Verdicts
- §5 OK — 对照 §5、§5.0
- §5.0 OK — 对照 §5、§5.0
- §5.1 RESOLVED — F-c6dcb553e0ff — "在默认特性下共 151 个测试，其中 47 个属于 `loader::tests`"
- §5.2 RESOLVED — F-b8ea44f6d0be — "L5 检查的是 **VMA 跨距**（末段 `VMA + memsz` 减首段 VMA）"
- §5.2 RESOLVED — F-c280d3e001be — "`check-layout.sh` 把生产镜像的布局不变量在宿主上判定完"
- §5.2 RESOLVED — F-fcba05dd6247 — "L9 的两种情形：跨距大于 `KERN_SIZE` 时链接期 `ASSERT` 先红"
- §5.3 RESOLVED — F-55c8214ec580 — "五项判据共同进入 PASS 条件（语义同一、表达式因架构而异）"
- §5.3 RESOLVED — F-621fa7125578 — "启动阶段的路标按顺序出现，缺哪条即卡在对应阶段"
- §5.4 RESOLVED — F-43b22c2a8008 — "已覆盖（CI 作业 `kernel-layout-assertions` 常驻）"
- §5.4 RESOLVED — F-8e53b6eca54d — "`test-higher-half` 只证明载体走到 `kmain`，不区分入口路径"
- §小结 OK — 对照 §小结、§5.4
- §术语 OK — 对照 §术语、§5.3

## Probes
- 未落地前置: §5.4 M13 的「aarch64/riscv64 入口 SP 对齐」把 riscv64 的对齐并进 asm 动作；riscv64 的 asm 只写 `mv sp, stack_top`，对齐来自 `boot_validate_and_prepare` 的预检。
- 回读: §5.3 的 `sp_exact` 共同语义写作「入口 SP 等于派生 `kern_stack_top`」，x86_64 表达式却是 `sp + 24 == kern_stack_top`；表达式正确，但共同语义要按「按 ABI 派生」读。
- 结构判定: 本章按宿主 → 布局 → 真机 → 反转核对推进，后一节只引用前一节的编号；M1–M13 与 M-1–M11 的区别已在 §5.4 开头点名。

SUBAGENT WORK END
