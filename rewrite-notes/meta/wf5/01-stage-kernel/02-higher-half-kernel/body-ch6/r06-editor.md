<!-- wf5 {"body_sha": "a29e1401d1cd0a724548fc65f2712acda6052077570ccaca23b8f2cf0c073c5a", "commit": "4f68274efc8f1a90ead04877d8f92054f8521153", "dispatch": "ses_wf502highebodych606editorc8852fd40a3f", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r06-b6e4b6db/artifact/body-ch6-730ca097.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r06-b6e4b6db/editor.prompt.md": 1.0}, "role": "editor", "round": "r06", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch6", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "outline-ch6": "3cae697da05f327e2c0ecdc35b38917dcd8cf19b3b1ef720b6fc1a074194df49"}} -->
## Findings
- [P0] §6.1 — 诊断注记「这三条路标只适用于测试载体的 `arch_boot` 链」与源码调用点矛盾：`boot_validate_and_prepare` 在 v1 发送（`prepare_kernel_image_v1`）与 v1 接收（`resume_additive`）同样打印 `kernel: v0 enter`，`build_bootstrap_root_and_enable` 在 v1 发送侧也打印 `kernel: step1+2 mappings ok`，生产直核 `arch_boot_impl` 三条全打，只有 `step0 validate ok` 仅限直核面。 — 最小修法：删去「只适用于测试载体」句，或改为「`step0 validate ok` 仅直核面打印；`v0 enter` 与 `step1+2 mappings ok` 在 v1 发送/接收路径也会出现（完整适用表见 01 篇 §6.1）」。 — 依据: outline-ch6:§6.1, §6.1
- [P0] §小结 — 末段重复「三条阶段路标只适用于测试载体的 `arch_boot` 链」，同样是错误范围断言（生产直核三条全打；v1 发送打 `v0 enter` 与 `step1+2 mappings ok`；v1 接收打 `v0`–`v4`），会误导启动日志判读。 — 最小修法：与 §6.1 诊断注记同步改成准确口径，或删除该括注。 — 依据: outline-ch6:§6.1, §小结
- [P0] §术语 — 「阶段路标」条写成 `v0 enter` → `step0 validate ok` → `step1+2 mappings ok` 且「缺哪条即停在哪一步」，对 v1 路径不成立：v1 发送/接收都不打印 `step0 validate ok`，按此定义会把未打印 `step0` 误判为停在 validate。 — 最小修法：注明 `step0 validate ok` 仅直核面打印（v1 路径无此条不等于未过校验），或把术语范围限定为直核面。 — 依据: outline-ch6:§构件声明, §术语
- [P3] §6.1 — 表第 6 条（`no kernel page size satisfies the layout` 行）怀疑对象只写「镜像跨距不是大页粒度的整数倍」，漏了 `layout_satisfies` 同时要求 `kern_virt_base`/`kern_phys_base` 按大页对齐这一支，确认动作也漏 L0/L3b/L3c（另第 2 行漏大纲所列 L9）。 — 最小修法：怀疑对象补「或虚拟/物理基址未按大页对齐」，确认动作补 L0/L3b/L3c（第 2 行补 L9）。 — 依据: outline-ch6:§6.1, §6.1
- [P3] §6.2 — 第一组注释只让比对 LOAD 行 VirtAddr−PhysAddr，未落实大纲给第一组的「比对各 `LOAD` 行 LMA 是否重叠」，而 L4 平移一致本身排除不了两段共用同一 `p_paddr`。 — 最小修法：第一组关键行补「并检查各 `LOAD` 行 `p_paddr` 无重复（§6.1 第 3 行）」。 — 依据: outline-ch6:§6.2, §6.2
- [P3] §6.2 — 中文引号与空格不统一：第五组围栏注释与第五条预期在中文句里用直引号 `"切栈已生效"`/`"跳转与切栈都已生效"`，且两处「是boot-shim」缺中英文间空格。 — 最小修法：改用全角“……”并把「是boot-shim」改成「是 boot-shim」。 — 依据: §6.2

## Verdicts
- §6 OK — 对照 §6, §6.0
- §6.0 OK — 对照 §6, §6.0
- §6.1 OPEN — 依据: outline-ch6:§6.1, §6.1
- §6.2 OK — 对照 §6.2, outline-ch6:§6.2
- §小结 OPEN — 依据: outline-ch6:§6.1, §小结
- §术语 OPEN — 依据: outline-ch6:§构件声明, §术语

## Probes
- 可删句: §6.2「第一条给出布局级结论，第二条给出单段读数；先静态、后动态，能避免把映射问题误判成链接问题。」复述本节已交代的静态排查顺序与结论。
- 结构判定: 诊断章结构齐备——章首使用说明、§6.1 分诊表、§6.2 五组命令、路由小结与术语表均在位。
- 未读懂处: 除阶段路标适用范围的错误断言（已列 finding）外，其余命令与读数均可对照源码复核。

SUBAGENT WORK END
