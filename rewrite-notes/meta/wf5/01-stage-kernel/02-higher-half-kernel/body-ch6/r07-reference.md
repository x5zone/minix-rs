<!-- wf5 {"body_sha": "24e2e7842beb41264371690344c6e2059559693fab10405e1a8423eb388fd754", "commit": "52c6298778723b7f5657251b6f7ec4318eb2cbe8", "dispatch": "ses_wf502highebodych607refereccecd5b7c0d3", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r07-ca27df5e/artifact/body-ch6-7cfa8669.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r07-ca27df5e/reference.prompt.md": 1.0}, "role": "reference", "round": "r07", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch6", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "outline-ch6": "3cae697da05f327e2c0ecdc35b38917dcd8cf19b3b1ef720b6fc1a074194df49"}} -->
## Findings
- [P3] §6.2 — 第五组注释把「切栈已生效」写成 §4.4 的引文，但全文检索显示该句不在 §4.4（§4.4 只有切栈对照表，无此字样），参考读者按引文回查 §4.4 会落空 — 去掉引号改写为「即切栈已生效的现场证据」，或改引 §4.4 切栈对照表中的原句 — 依据: §6.2、outline-ch6:§6.2
- [P3] §术语 — 「阶段路标」条只说明 `step0 validate ok` 的适用面，未交代 `v0 enter`、`step1+2 mappings ok` 的链路差异，也没有 §6.1 诊断注记已有的「完整适用表见 01 篇 §6.1」指路，参考读者从术语查到三条路标后仍须回读 §6.1 才能判断某条缺失是否正常 — 在该条末尾补上「完整适用表见 01 篇 §6.1」，并与 §6.1 诊断注记的适用面口径对齐 — 依据: §术语、outline-ch6:§构件声明

## Verdicts
- §6 OK — 对照 §6. 诊断、§6.0、§6.1、§6.2、§小结、§术语
- §6.0 OK — 对照 §6.0、outline-ch6:§Ch6 大纲（诊断）
- §6.1 OK — 对照 §6.1、outline-ch6:§6.1
- §6.2 OK — 对照 §6.2、outline-ch6:§6.2
- §小结 OK — 对照 §小结、outline-ch6:§构件声明
- §术语 OK — 对照 §术语、outline-ch6:§构件声明

## Probes
- 缺数字: §6.2 第一组 — 注释只写「首段 PhysAddr 应当是链接脚本里的 KERNEL_PHYS_BASE」，未给三架构期望数值，x86_64 的 0x80200000 要到第五组才出现
- 回读: §6.1 第 4/5 行 — kern_virt_base/kern_stack_top 的派生需回读 §3.3 与 §6.2 第五组，表内只给符号名
- 结构判定: 速查入口齐全（§6.1 分诊表、§6.2 五组命令、§小结 路由表、§术语 4 条），可按现象在合理跳转内查到命令与预期读数

SUBAGENT WORK END
