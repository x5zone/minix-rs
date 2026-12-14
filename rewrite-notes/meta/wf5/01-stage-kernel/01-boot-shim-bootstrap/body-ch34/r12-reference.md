<!-- wf5 {"body_sha": "e4c01cbd8055ad67f581a6f3e616c2620a15050552fff07d9bb0b405c03d2aac", "commit": "5a68439e2c47c7865eb164ae69d60043816c3ec7", "dispatch": "ses_wf501bootbodych312refere0842410e6e67", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r12-4f20fb6b/artifact/body-ch34-9d7d33c6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r12-4f20fb6b/reference.prompt.md": 1.0}, "role": "reference", "round": "r12", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §4.5 — 落地区权威表的六个 store 与名字池都只是行内代码，没有 `[symbol](path)` 锚点，全节只有 `MEMMAP_REGION_STORE_LEN` 在正文链到 `globals.rs`，读者无法从容量表跳到定义。 — 给表中各 store 名加指向 `os/kernel/src/globals.rs` 的 Markdown 链接，或在表下统一注明定义位置。 — 依据: outline-ch34:§4.5

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, code:§Ch3. 决策清单
- §3.2 RESOLVED — F-7be543631b21 — "主表十处 + 表外两处（前导空白一处；`cttyline`/`cttybaud` 合为一处），合计十二处"
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5
- §3.6 OK — outline-ch34:§3.6
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8
- §4 OK — outline-ch34:§Ch4 大纲（实现）
- §4.1 OK — outline-ch34:§4.1
- §4.2 OK — outline-ch34:§4.2
- §4.3 OK — outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — outline-ch34:§4.4
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 缺数字: §4.8 只有概念定义；Direct Map 窗口的数值上界（`BOOT_IDENTITY_MAP_END = 0x1_0000_0000` 与 VM DM 上界取小）要回 §4.2.1 查
- 回读: wire 版本索引（v7→v8 184→160、v8→v9 仍 160、v9→v10 160→128）只写在 §3.4.1，查历史版本要从 §3.2.3.1 跳回该节

SUBAGENT WORK END
