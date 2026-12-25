<!-- wf5 {"body_sha": "5f02b5203708103f7477866de2a1b8ce239d5e762fc7c3e83fdcb8698b1fe5ba", "commit": "51add634484b69139cbe0287ffa378b12aa1ef64", "dispatch": "ses_wf502highech708mappind0c5a3e52106", "reads": {"prompt/briefs/mapping-auditor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/ch7/r08-5db93b70/artifact/ch7-5eb8bad0.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/ch7/r08-5db93b70/inputs/body-ch34-b0bcf02c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/ch7/r08-5db93b70/inputs/body-ch5-0009a4fe.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/ch7/r08-5db93b70/inputs/body-ch6-32c03c1d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/ch7/r08-5db93b70/mapping-auditor.prompt.md": 1.0}, "role": "mapping-auditor", "round": "r08", "rules": "bd09d2a4b7ff84ca", "unit": "ch7", "upstream": {"body-ch34": "b0bcf02cbb66d05a509f1e08572f004f040c3f120097809f26db4f9de4cdb55e", "body-ch5": "0009a4fea592375cef7bbe3c8432d136f233e0ddb05902575a3f8004294001d3", "body-ch6": "32c03c1d51a3bbee5edd76275a07445adb10b95b5541e702eb4d594168c67e7a"}} -->
## Findings
- [P3] §7.5 ↔ body-ch34:§3.7 — 括注/指路：`boot_validate_and_prepare` 行写「建根前校验与子步路标」，但该行列出的 body-ch34:§3.3、body-ch34:§3.5、body-ch34:§3.7、body-ch34:§4.3、body-ch34:§4.5 与 body-ch5:§5.4 均未出现「子步路标」这一概念（body-ch5:§5.3 只定义 `kernel: v0 enter` → `step0 validate ok` → `step1+2 mappings ok` 三条阶段路标），读者按相关章节查不到该说法 — 最小修法：改为「建根前校验与能力快照采集」或删去「与子步路标」 — 依据: body-ch34:§3.3, body-ch34:§3.5, body-ch34:§3.7, body-ch34:§4.3, body-ch34:§4.5, body-ch5:§5.3, body-ch5:§5.4
- [P3] §7.5 ↔ body-ch34:§4.5 — 指路不完整：自引导薄壳行只列 aarch64 的 `bootface_a64`，未列同节点名的 riscv64 薄壳 `bootface`（body-ch34:§4.5 写两个自引导面收成薄壳 `bootface.rs` 与 `bootface_a64.rs`） — 最小修法：在该行 Rust 侧补 `bootface`（riscv64 薄壳） — 依据: body-ch34:§4.5, §7.5

## Verdicts
- §7 OK — 对照 §7.1、§7.2、§7.3、§7.4、§7.5、body-ch34:§3、body-ch34:§4、body-ch5:§5、body-ch6:§6：入口真值、四条不变量指引与前后篇落点均能兑现，未发现指错章或阻断级漏映射
- §7.1 OK — 对照 §7.1、body-ch34:§3.6、body-ch34:§4.5、§7.5：Direct Map 归属、01/03/04/05/07 篇与页表篇条目的描述均与上游一致
- §7.2 OK — 对照 §7.2、body-ch34:§3.1、body-ch34:§3.2、body-ch34:§3.5、body-ch34:§4.1、body-ch34:§4.2、body-ch34:§4.3、body-ch5:§5.2、body-ch6:§6.2：C 源码路径真实存在，主干文件覆盖上游引用
- §7.3 OK — 对照 §7.3、body-ch34:§3、body-ch34:§4、body-ch5:§5.1、body-ch5:§5.2、body-ch5:§5.3、body-ch5:§5.4、body-ch6:§6.2、§7.5：清单 36 个 .rs 与所列脚本/链接脚本路径均存在，除已豁免项外与正文锚点一致
- §7.4 OK — 对照 §7.4、body-ch5:§5.1、body-ch5:§5.2、body-ch5:§5.3、body-ch5:§5.4、body-ch6:§6.2：宿主测试、布局断言、真机门、GDB 与 §6.2 五组命令均可兑现（aarch64 占位已豁免）
- §7.5 OK — 对照 §7.5、body-ch34:§3、body-ch34:§4、body-ch5:§5、body-ch6:§6：50 行 C↔Rust↔章节双向对账完成，相关章节均能兑现；仅记录上述 2 条 P3 指路/括注问题

## Probes
- 对账: §7.1–§7.5 逐条核对 body-ch34:§3.5、body-ch34:§4.3、body-ch34:§4.5、body-ch5:§5.2、body-ch5:§5.3、body-ch6:§6.2 与 os/kernel/src、os/kernel-image、os/arch 锚点，§7.5 表 50 行符号双向可查，C/Rust 路径与命令可复算。
- 结构判定: §7.2 与 §7.3 清单路径均存在，§7.5 三列表格无缺列，条目按「C 侧符号行在前、Rust 侧符号行在后」稳定排序。

SUBAGENT WORK END
