<!-- wf5 {"body_sha": "f4a785ad22762a58000d6540985d8818f0b7913a9a9d60476bbf71462e0fddbf", "commit": "e591782b97a5a0be748c17b73426175a43a0bfe9", "dispatch": "ses_wf501bootbodych307design24a6630feb37", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r07-96c4ff36/artifact/body-ch34-dd11c06d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r07-96c4ff36/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r07", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §4.1 — 未给出 resume_additive 的内部顺序（outline §4.1 要求 DM 规划 → store_kernel_info → establish_boot_dm → jump_to_kmain），§4.6 的「（§4.1）」回指落空。 — 在 §4.1 补这句顺序。 — 依据: outline-ch34:§4.1, code:§Ch4. 衔接声明
- [P2] §4.4 — 「共享校验体覆盖……三个镜像跨度字段」不实：validate_view 只查 kern_size 与 kern_phys_base，kern_virt_base 由 check_boot_postconditions 单独检查。 — 改为「……与 kern_size/kern_phys_base 两个跨度字段；kern_virt_base 由 check_boot_postconditions 查」。 — 依据: code:§Ch2. 四条不变量, §3.7
- [P3] §3.3 — SourceRecord 的「身份组」把 id 与 local_source 并列成编号/下标，未说明 id 只是 local_source 的 72 B wire 布局别名。 — 按 P-4 注明：语义身份用 (input_object, local_source)，id 只是布局别名。 — 依据: code:§Ch3. 决策清单
- [P3] §3.3 — 按通路的内核/模块占用与 32 位端口 4 GiB 截断两处三架构差异未带 [ARCH: …]，设计与代码都有对应标签。 — 逐处补标或并入该节现有 [ARCH] 行。 — 依据: code:§Ch1. 核心抽象
- [P3] §4.7 — 同一组设计侧不变量前文写作 I1–I4，此处写作 D-I1–D-I4，与大纲/设计的 D- 命名并存。 — 在 §3 开头点明「本章 I1–I4 即 D-I1–D-I4」，或全章统一。 — 依据: outline-ch34:§本质 / 大纲原则

## Verdicts
- §3 OK — code:§Ch1. 核心抽象, outline-ch34:§Ch3 大纲（设计决策）
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OK — code:§Ch1. 核心抽象, outline-ch34:§3.2
- §3.3 OK — code:§Ch3. 决策清单, outline-ch34:§3.3
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OPEN — 依据: outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 OK — outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OPEN — 依据: code:§Ch2. 四条不变量, §3.7
- §4.5 OK — outline-ch34:§4.5, code:§Ch3. 决策清单
- §4.6 OK — outline-ch34:§4.6, code:§Ch4. 衔接声明
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 阅读覆盖: 九份必读全文读完（任务说明 164 行、本章 859 行、大纲 186 行、设计 53 行、fact 93 行、L0/doc-review/style/brief 全读）。
- 偏移核对: 信封 18 个字段偏移与 offset_of! 断言一致；分区算术 2304/6400/6784/6848/7872/29184/32768 全部对得上。
- 容量核对: WIRE_* 与 globals.rs 的落地区 128/256/12/4/1024/296 逐一相等。
- 依赖方向: 四份 Cargo.toml 与 §3.5.2 结论一致：kernel 不依赖 boot-shim/uefi。
- 三处 ARCH 对照: P-7/P-8/P-9 的正文标签与设计、代码标签语义一致；P-1/P-5 与 4 GiB 等标签在正文缺失（已记 §3.3 的 finding）。
- 入口寄存器: rbx/x0/a0 的交接与 os/kernel/src/lib.rs 的 jump_kernel_image_v1 一致。

SUBAGENT WORK END
