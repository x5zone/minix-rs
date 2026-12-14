<!-- wf5 {"body_sha": "163664c013e30dbf87cc62484ff5d12c91bb61bb7bcc2f823a21261b8cff9438", "commit": "5bf9e8229d865b83f684192b786461c1e5d69217", "dispatch": "ses_wf501bootoutline31instru9cbdc463fb48", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r31-9c142048/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r31", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §3.2 — 学会什么要求“指出每条在 `GET_MONPARAMS` 上的可观察差异”，但讲什么已声明 `cttyline`/`cttybaud` 两侧 `GET_MONPARAMS` 字节相同（差异在 C 另写的 `kinfo` 专用字段），学习目标与内容不自洽。 — 把学会什么改为“指出每条的可观察差异（多数在 `GET_MONPARAMS`；`cttyline`/`cttybaud` 在 C 的 `kinfo` 专用字段）”。 — 依据: code:§Ch3. 决策清单
- [P3] §4.5 — 学会什么要求“容量不够时为什么会 fail-closed”，但讲什么只列了每个 store 的容量与“为什么必须落地”，没有交代容量不足时的失败行为。 — 在讲什么补一句“解码条目数超出 store 容量即 fail-closed（固定 `.bss` 无堆可退）”，或删掉该问法。 — 依据: code:§Ch3. 决策清单

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — §本质 / 大纲原则, §审查
- §本质 / 大纲原则 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §构件声明
- §构件声明 OK — §Ch3 大纲（设计决策）, §Ch4 大纲（实现）
- §Ch3 大纲（设计决策） OK — §3.1, §3.8
- §3.1 OK — code:§Ch1. 核心抽象, fact:fact#F4
- §3.2 OK — code:§Ch3. 决策清单, fact:fact#F1
- §3.3 OK — code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — code:§Ch3. 决策清单
- §3.5 OK — code:§Ch3. 决策清单
- §3.6 OK — code:§Ch3. 决策清单, fact:fact#F3
- §3.7 OK — code:§Ch2. 四条不变量
- §3.8 OK — code:§Ch2. 四条不变量, fact:fact#F2
- §Ch4 大纲（实现） OK — §4.1, §4.9
- §4.1 OK — code:§Ch4. 衔接声明
- §4.2 OK — code:§Ch4. 衔接声明
- §4.3 OK — code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 RESOLVED — F-1dd6a09dc9af — "宿主与 QEMU 不构造冲突常量"
- §4.4 OK — code:§Ch1. 核心抽象, code:§Ch4. 衔接声明
- §4.5 OK — code:§Ch3. 决策清单
- §4.6 OK — code:§Ch4. 衔接声明
- §4.7 OK — fact:fact#F1, fact:fact#F2, code:§Ch4. 衔接声明
- §4.8 OK — code:§Ch4. 衔接声明
- §4.9 OK — code:§Ch4. 衔接声明
- §审查 OK — §本质 / 大纲原则

## Probes
- 前置缺口: §4.2 的 LMA 与 §4.1 的 MNXBOOT1 在本大纲内首次出现即使用（前者指物理装载地址，后者指 U-Boot 文件表）；若 Ch1/Ch2 未引入，读者会悬空。
- 回读: §3.7 的五处门链顺序与 §4.1 的接收链描述一致：成对校验在 `resume_boot_pt_alloc` 之前，`store_kernel_info` 只发布已校验快照。
- 结构判定: Ch3 按决策编号组织、Ch4 按五条发送侧加接收落点组织，两章共用同一套 3+2 分类，没有第三套分类。

SUBAGENT WORK END
