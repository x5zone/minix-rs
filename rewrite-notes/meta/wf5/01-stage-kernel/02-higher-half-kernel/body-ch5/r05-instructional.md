<!-- wf5 {"body_sha": "84a3876b7ee0ecffa14d2456b28cfa6580fc7874aa5832daaec413338b299e74", "commit": "c9c8fe57aa4d4091e5191ad741cdad449dfd528b", "dispatch": "ses_wf502highebodych505instru11b316f6bde6", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r05-fe2e17e0/artifact/body-ch5-9ed63a29.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r05-fe2e17e0/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r05", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.2 — `kern_size`、`KERN_SIZE`、`_kern_size` 三个形近名同场出现却无一句区分。 — 在 L9 行补一句三者对照：段表派生字段 / bootface 共享常量（L9 对账二者）/ C 侧链接脚本值。 — 依据: §5.2, §5.4
- [P3] §5.2 — L5 行的「回退档」含义不明，读者不知道指哪一档。 — 改成具体档位，或先补一句页尺寸阶梯。 — 依据: §5.2
- [P3] §5.4 — 「链尾证据」在失败现场与小结先用、章末术语表才定义。 — 首次使用处补半句定义（只证明链最终到达某点，不证明中间次序）。 — 依据: §5.4, §小结
- [P3] §5.4 — 五项不可证项挤在一条长句里，读者要逐项拆开才能对账。 — 拆成五条列表，每项一句。 — 依据: §5.4

## Verdicts
- §5 OK — 对照: §5.0、§5.1
- §5.0 OK — 对照: §5.2、§5.3、§5.4
- §5.1 OK — 对照: outline-ch5:§5.1、§5.0
- §5.2 OK — 对照: outline-ch5:§5.2、§5.0
- §5.3 OK — 对照: outline-ch5:§5.3、§5.0
- §5.4 OK — 对照: outline-ch5:§5.4、§5.0
- §小结 OK — 对照: §5.4、§5.3
- §术语 OK — 对照: §5.0、§5.2、§5.4

## Probes
- 未落地前置: §5.0 的阅读基础只列第 4 章启动路径与 cargo test 读法；§5.2 需要会读 ELF 段表的 VMA/LMA，§5.3 需要会读入口寄存器约定，这两项没有在前置清单落地。
- 结构判定: 节序 5.0 导读 → 5.1 宿主 → 5.2 布局 → 5.3 真机 → 5.4 反向核对 → 小结 → 术语成立，无需调整。

SUBAGENT WORK END
