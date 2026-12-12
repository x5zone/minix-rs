<!-- wf5 {"body_sha": "c535223fb8545e00ffd439364e6738df00786d2b94be4c6063cc07251340940d", "commit": "66e75620ef4f8f0e556ec7b3a9b7c889e8cf6a60", "dispatch": "ses_wf501bootbodych115refere02df05cdb1b7", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r15-a3da35ed/artifact/body-ch12-5f27c055.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r15-a3da35ed/reference.prompt.md": 1.0}, "role": "reference", "round": "r15", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings

（无）

## Verdicts

- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、§1.0：章首段陈述总问题，子节入口与回指齐全。
- §1.0 OK — 对照 outline-ch12:§1.0、§1.2：三问开场与范围边界（02/03 篇）齐全。
- §1.2 OK — 对照 outline-ch12:§1.2、fact:fact#F2：I1–I4 的判据与破坏形态齐全，代码落点可从 §2.1 回查。
- §1.3 OK — 对照 outline-ch12:§1.3、fact:fact#F3：三条对照行齐，riscv64 明标示意，路径数量归 Ch3。
- §1.4 OK — 对照 outline-ch12:§1.4、§1.1、§1.2、§1.3：自检表每行可回指，缺项汇总在位。
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）、§2.0：章首承接句与接收段的展开顺序齐全。
- §2.0 OK — 对照 outline-ch12:§2.0、fact:fact#F1：签名、两次 memcpy 与源/目标/长度表齐全。
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F2：I4→I2→I3 的节选与结论逐段在位。
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F5、§2.0：记账节选与字段表齐全，表题声明不是全集。
- §2.3 OK — 对照 outline-ch12:§2.3、§2.1：五步清单与行序说明齐全，并指回 §2.0–§2.2。
- §1.1 RESOLVED — F-ad0488eb2a22 — "为什么暂存 `kmessages` 不能当最终全局？因为它也要先复制进 `.usermapped` 全局 `kmessages`（`kmess` 别名，§1.2 的 I1）"

## Probes

- 缺数字: §1.2 的 I1 行只给判据，未给 §2.0 代码指针；核对两次 memcpy 要先读 §2.3 清单再跳回 §2.0。
- 回读: §2.1 的 I4 段（NULL→strncmp 链）与 §1.2 的 I4 行对照着读更顺；单独打开 §2.1 也能拿到完整链。
- 结构判定: 可当参考手册用：§1.4 覆盖概念层、§2.3 覆盖代码层，随机翻到任一小节可在一到两跳内回到定义或锚点。

SUBAGENT WORK END
