<!-- wf5 {"body_sha": "7ad96c4f01bdf8c4b5eb82daaeda6750eb8d07036aab52147d0966bc8a40ee1a", "commit": "86d670fa57fee81774e3cf79b60b8a6b70ef4f20", "dispatch": "ses_wf501bootbodych310navigaf6827361df53", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r10-4e9b2afa/artifact/body-ch34-f92a44eb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r10-4e9b2afa/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r10", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §4.1 — 「resume_additive 的内部顺序」只列四步，缺 `boot_validate_and_prepare`（§3.7、§4.8 都列）与 `set_current_root_phys`（§4.8 列），同一链在三处列法不同。 — 把「内部顺序是」改为「发布段顺序是」并补「（完整步骤见 §4.8）」，或按 §4.8 列全。 — 依据: §3.7, §4.8
- [P3] §3.2 — `DM` 首次出现（「建立 DM 覆盖时必须列入」）既未展开也未指路，Direct Map 的定义到 §4.8 才出现。 — 首次出现写「Direct Map（DM，见 §4.8）」。 — 依据: §3.2, §4.8
- [P3] §3.2 — 「被删的 22 个字段」「19 行」与上表实际的 20 行不符（`mbi` 行是否计入未说明）。 — 在括注里补「不含 `mbi` 一行」，或按表改为 20 行/23 个字段。 — 依据: §3.2, outline-ch34:§3.2
- [P3] §3.1 — 表头把 `FW_PAYLOAD` 直核形态的例外条款指到接线状态小节之后，但例外条款就在该小节内、现状表之后，按字面读者会走到 §3.2。 — 改为「见接线状态小节末的例外条款」。 — 依据: §3.1

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, code:§Ch3. 决策清单
- §3.2 OK — outline-ch34:§3.2, code:§Ch3. 决策清单
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1
- §4.2 OK — outline-ch34:§4.2
- §4.3 OK — outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 跳读点: §3.2.2 参数表十二条分歧——独立话题，第一次读可按 §3.2 的五行走线跳过，回头再读。
- 结构判定: 两章都有小结（§3.8 末与 §4.9 下的「本章小结」），章末结论可定位。
- 回读: §4.1 与 §4.8 对 resume_additive 的步骤列表需对照读，差异已记入 Findings。

SUBAGENT WORK END
