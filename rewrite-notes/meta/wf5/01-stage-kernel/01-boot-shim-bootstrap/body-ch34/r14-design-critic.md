<!-- wf5 {"body_sha": "f93e7e8f4d7aeb85440298f88286482d3e97e9db1ccb86a194b6e210d34036cf", "commit": "b35ebc4b177db0132eeb40edd5cebbfa5c79076c", "dispatch": "ses_wf501bootbodych314design3074faca599c", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r14-1df52b09/artifact/body-ch34-1ba5cf01.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r14-1df52b09/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r14", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings

- [P0] §3.2 — `mods_with_kernel`/`kern_mod` 两行断言“C 里它只为一个用途”，但 VM 的 `pt_init` 读 `kern_mod` 定位内核物理段，`main.c` 还用 `mods_with_kernel` 给 boot 模块记账。 — 补出 VM 侧用途并写清 Rust 接管者（`kern_*` 标量、`VmBootHandoff`），或把“只为一个用途”限定为“内核引导侧”。 — 依据: §3.2, fact:fact#F1
- [P2] §4.2 — `AMBIGUOUS` 的来源写成“UEFI 2.5 与 2.10 两套官方文本”，冻结代码的基线说明是 UEFI 2.10/2.11（PDF 表与规范仓库/EDK2 分支命名冲突）。 — 改成 2.10/2.11，或删去版本号只保留“两套官方文本命名冲突”。 — 依据: §4.2, §4.1
- [P2] §3.4 — 信封版本史（v7→v8 184→160、v8→v9 保持 160、v9→v10 160→128）在冻结代码与 C 源里没有对应，当前代码只断言 v10 与 128 B。 — 删去历史数值，或只保留“当前 v10，布局见 §3.2.3.1”。 — 依据: §3.4, code:§Ch3. 决策清单
- [P2] §3.7 — 门链没有写出 `validate_view` 的分级依据（声明 RAM 权威时 `Some` 走严格、`None` 走宽松），也没写 `authority_has_source_record` 只比对 `input_object`，这两点是 D-I4 的契约原文。 — 在头门段补一句分级依据，并在门表里注明只比 `input_object`。 — 依据: §3.7, code:§Ch2. 四条不变量
- [P2] §4.1 — 大纲要求讲 U-Boot 准备段“文件超出 staged 槽位时按槽位截断并告警”，正文只写了 argv/路径/槽位越界的 fail-closed，没有提 `staged_elf_used_len` 对 kernel ELF 与模块的截断告警。 — 在该段补一句截断告警，或移到 §4.3 并在 §4.1 回指。 — 依据: §4.1, outline-ch34:§4.1
- [P2] §4.7 — `alloc_lowest` 一段说 64 位对应机制是“AP 停车邮箱加启动记录”，但 `smp.rs` 记录 `AP_GO` 停车邮箱已删除（非当选核本地 wfi），`bootface_a64.rs` 也明确说没有 `AP_GO` 邮箱。 — 改成“AP 启动记录（`ap_record`）加 PSCI CPU_ON 投递，非当选核本地 park”。 — 依据: §4.7, §4.1
- [P2] §4.7 — D-I4 写成“对应 kmain 入口先复制后消费”，与大纲指定的“覆盖 `boot_procs` 与 `cstart` 之前的 `sizeof` 断言、且区别于 I1”不一致，读者会把 D-I4 与 D-I3/I1 混同。 — 按大纲改写 D-I4 的对应并保留与 I1 的分工说明。 — 依据: §4.7, code:§Ch2. 四条不变量

## Verdicts

- §3 OK — 对照 §3, outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — 对照 §3.1, outline-ch34:§3.1, fact:fact#F4
- §3.2 OPEN — 依据: §3.2, fact:fact#F1
- §3.3 OK — 对照 §3.3, outline-ch34:§3.3, fact:fact#F5
- §3.4 OPEN — 依据: §3.4, code:§Ch3. 决策清单
- §3.5 OK — 对照 §3.5, outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — 对照 §3.6, outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OPEN — 依据: §3.7, code:§Ch2. 四条不变量
- §3.8 OK — 对照 §3.8, outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — 对照 §4, outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OPEN — 依据: §4.1, outline-ch34:§4.1
- §4.2 OPEN — 依据: §4.2, §4.1
- §4.3 OK — 对照 §4.3, outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — 对照 §4.4, outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — 对照 §4.5, outline-ch34:§4.5, code:§Ch1. 核心抽象
- §4.6 OK — 对照 §4.6, outline-ch34:§4.6, code:§Ch3. 决策清单
- §4.7 OPEN — 依据: §4.7, §4.1
- §4.8 OK — 对照 §4.8, code:§Ch4. 衔接声明
- §4.9 OK — 对照 §4.9, code:§Ch4. 衔接声明

## Probes

- 回读: 九份必读材料全部读满（正文 863 行分两段读完），未用 offset/limit 截断必读文件。
- 结构判定: Ch3 决策加 Ch4 实现的节序与 outline-ch34 的章界一致，未发现章界错置。
- 未读懂处: 无；§3.2.4 的两条候选已按 [观测] 标注未排除，符合证据边界。
- 可删句: 无。

SUBAGENT WORK END
