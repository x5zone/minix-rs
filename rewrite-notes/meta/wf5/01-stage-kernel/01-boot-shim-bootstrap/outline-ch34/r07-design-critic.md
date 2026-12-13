<!-- wf5 {"body_sha": "40e1ba3c534d7f5d6507350a4fc9f4985eb5a1e5fbbf53d47e094f3ed32a0508", "commit": "3fce3fc3602a1f5e5e8cafc25e15cbdbe8613aa5", "dispatch": "ses_wf501bootoutline07design04dc7b5e4ab4", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r07-b73bfead/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r07", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P1] §3.2 — §3.2.1 说 `KernelInfo`「由接收侧从已校验切片直接构造」，但冻结代码 [arch_boot_resume_v1](os/kernel/src/lib.rs:arch_boot_resume_v1) 的跨镜像路径是解码落 `.bss` → 构造 `KernelInfo` → 再跑 `validate_requiring_sources`/`check_boot_postconditions`，§4.1 也写成对校验在构造之后，这句话把跨镜像路径的严格校验时序提前了 — 改成「由接收侧从已解码落盘的切片直接构造，成对校验随后在消费前跑」，与 §3.7/§4.1 对齐 — 依据: code:§Ch2. 四条不变量, §4.1
- [P2] §3.3 — §3.3 讲覆盖审计时只说「逐字节对账」，没有落 D-I2 的同一取整规则（声明保留向外取整到整页；固件前缀由 `/memory` 经 `push_span` 内向取整，审计 `records_cover_mixed` 按类取整后再逐段链接），读者会把审计写成精确边界对账 — 在 §3.3「讲什么」补一句：审计与投影使用同一取整，声明保留向外、固件前缀保留 `push_span` 的内向取整，再逐段链接 — 依据: code:§Ch2. 四条不变量

## Verdicts

- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §本质 / 大纲原则 OK — 依据: code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §构件声明 OK — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §Ch3 大纲（设计决策） OK — 依据: code:§Ch3. 决策清单
- §3.1 OK — 依据: fact:fact#F4, fact:fact#F1
- §3.2 OPEN — 依据: code:§Ch2. 四条不变量, §4.1
- §3.3 OPEN — 依据: code:§Ch2. 四条不变量
- §3.4 OK — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.5 OK — 依据: code:§Ch3. 决策清单
- §3.6 OK — 依据: code:§Ch3. 决策清单, fact:fact#F4
- §3.7 OK — 依据: code:§Ch2. 四条不变量
- §3.8 OK — 依据: code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — 依据: code:§Ch4. 衔接声明
- §4.1 OK — 依据: code:§Ch4. 衔接声明
- §4.2 OK — 依据: code:§Ch4. 衔接声明
- §4.3 OK — 依据: code:§Ch3. 决策清单
- §4.4 OK — 依据: code:§Ch1. 核心抽象
- §4.5 OK — 依据: code:§Ch1. 核心抽象, code:§Ch4. 衔接声明
- §4.6 OK — 依据: code:§Ch3. 决策清单
- §4.7 OK — 依据: code:§Ch4. 衔接声明, fact:fact#F1, fact:fact#F2
- §4.8 OK — 依据: code:§Ch4. 衔接声明
- §4.9 OK — 依据: code:§Ch4. 衔接声明
- §审查 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch2. 四条不变量

## Probes

- 未读懂处: §3.2.1 的「已校验切片」与 §4.1 的「构造后成对校验」次序读不齐
- 回读: 回读 §3.7 门链、§4.1 跨镜像链与 arch_boot_resume_v1，确认 decode→construct→validate
- 结构判定: Ch3 类型→不变量→路径→门链，Ch4 入口→动作→落地区→对照，依赖边成立
- 三架构判定: §3.3 与 §3.6 都给了 [ARCH] 差异并点明语义同一

SUBAGENT WORK END
