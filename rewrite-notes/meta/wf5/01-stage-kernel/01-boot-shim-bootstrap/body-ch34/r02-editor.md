<!-- wf5 {"body_sha": "25cd33f285ebc70f6309af9b8a9082a68ccdfb9399a8167b9e5e8a390c3d12d6", "commit": "eae1d3cf2c050f84b4a926822e0795a34b2e17bb", "dispatch": "ses_wf501bootbodych302editor75a8bc8ec3b6", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r02-6a519c85/artifact/body-ch34-d3a8ec43.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r02-6a519c85/editor.prompt.md": 1.0}, "role": "editor", "round": "r02", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "601c4a3bc94323beae1d5763c532457b75efb85195bd311433c0c4ad535ee128", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "eb4b2605e1fb713319143ac5f8d97f3abdad2ed294665d0a3674f2036e4b8522"}} -->
## Findings
- [P2] §4.5 — 消费字段列写 `KernelInfo::validate`，但源码锚点里 `KernelInfo` 没有 `validate` 方法（只有 `validate_requiring_sources`，非严格入口是 `BootReport::validate_before_tables`，内部 `validate_view(None)`），与 §3.3 已改正的口径也自相矛盾 — 把该单元格的 `KernelInfo::validate` 改为 `BootReport::validate_before_tables` — 依据: code:§Ch2. 四条不变量, §3.3

## Verdicts
- §3 OK — outline-ch34:§本质 / 大纲原则, outline-ch34:§构件声明, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4, fact:fact#非主线
- §3.2 RESOLVED — F-3c1c7ff6036b — "`KernelInfo` 的语义载荷共 10 个字段（`report` 内 9 个 + `authority`）"
- §3.2 RESOLVED — F-5afce2a9e15f — "| 1 | 重复键 | 删除任意位置的首条同名记录，再把新值追加到末尾；后写胜出且新记录移到末尾 |"
- §3.2 RESOLVED — F-c91fe25dbd24 — "参数表语义规约化：十条可观察分歧"
- §3.3 RESOLVED — F-333993c91654 — "非 strict 入口 `BootReport::validate_before_tables`（内部 `validate_view(None)`）只在 `source_records` 非空时复核"
- §3.3 RESOLVED — F-668e0dc82dbe — "投影前还有三道必须写明的判据：`reg` 字节长度不是地址/长度单元宽度的整数倍时，`DtbMemoryMap` 在投影前拒绝（`UnsupportedMemoryReg`）"
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch4. 衔接声明
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, outline-ch34:§构件声明
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2, fact:fact#F5
- §4.3 OK — outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.4 OK — outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OPEN — 依据: code:§Ch2. 四条不变量, §3.3
- §4.6 OK — outline-ch34:§4.6, code:§Ch3. 决策清单
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, outline-ch34:§构件声明

## Probes
- 可删句: §4.4 — “凡是能由编译期常量推导的，都不进入交接面”与 §3.2.1 台账重复，可收进一处。
- 结构判定: Ch3 讲四类型与门链的设计取舍、Ch4 讲五路径与六落地区的 Rust 落地，分工清楚，无构件越界。
- 回读: 五条生产/辅助路径全接线、riscv64 UEFI shim 未接线在 §3.1.1 与 §3.6 口径一致。

SUBAGENT WORK END
