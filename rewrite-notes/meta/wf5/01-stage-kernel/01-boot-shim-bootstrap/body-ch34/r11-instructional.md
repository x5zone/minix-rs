<!-- wf5 {"body_sha": "327794ad8057ee3f6b9c1533d7399d3bda17c4dbbd376dba45657a45a7c3da02", "commit": "87812b5cc1edc8c5056dd143fb0c87174f9a446b", "dispatch": "ses_wf501bootbodych311instru7835aca0f30b", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r11-5ea391e0/artifact/body-ch34-8b1f0b99.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r11-5ea391e0/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r11", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §3.2 — §3.2.1 的「接管者」括注称该栏一律为 KernelInfo 侧去向，但 kmessages、do_serial_debug 等行是独立设施或内核内部结构。最小修法：括注限定到 nr_procs/nr_tasks/release/version。依据: outline-ch34:§3.2
- [P3] §3.2 — §3.2.2 直接进十条分歧表，未先立住 normalize_param_buf 的规约规则（规则只在 §3.2.1 的 param_buf 条）。最小修法：表前加一句规则摘要并指路 §3.2.1。依据: outline-ch34:§3.2
- [P3] §4.4 — §4.4.1 的共享校验体清单与 §3.7、§4.4 各一份且互有缺项（本节缺 platform_sources 与两表升序），读者不知哪份完整。最小修法：本节给完整清单，另两处回指。依据: outline-ch34:§3.7
- [P3] §4.5 — 名字池的同一检查：表写「非 UTF-8 panic」，正文写「要求 ASCII」，对非 ASCII 的合法 UTF-8 预期不同。最小修法：按源码统一口径，说明 ASCII 是协议约定还是被强制检查。依据: outline-ch34:§4.5

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 对照 outline-ch34:§3.1、code:§Ch3. 决策清单、fact:pre
- §3.2 RESOLVED — F-83b35b51a5d9 — "被删的 23 个字段逐个的去向（20 行含 `mbi` 行"
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch2. 四条不变量、fact:fact#F5
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单、fact:fact#F5
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch4. 衔接声明
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.2 OK — 对照 outline-ch34:§4.2、code:§Ch4. 衔接声明
- §4.3 OK — 对照 outline-ch34:§4.3、code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OK — 对照 outline-ch34:§4.5、code:§Ch4. 衔接声明
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch3. 决策清单
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1、fact:fact#F2
- §4.8 OK — 对照 outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 未落地前置: §3.3 与 §3.2.3.1 先用「bump 池 / bump 页 / bump 三件套」，其定义在 §3.4.2 与 §3.5.1 才出现；建议首次使用处补一句「bump = 只前进不回收的线性分配器」或指路 §3.4。
- 概念依赖: §3.1 语义边界 → §3.2 四类型与字段台账 → §3.3 两表与来源 → §3.4 换手 → §3.5 取件与依赖 → §3.6 五路径 → §3.7 门链 → §3.8 反例；Ch4 依次 §4.1 入口 → §4.2 UEFI → §4.3 取件 → §4.3A 直核 → §4.4 接收 → §4.5 落地区 → §4.6 换手 → §4.7 C 对照 → §4.8 DM → §4.9 边界，未见倒置。
- 节序建议: 维持大纲顺序；§3.2.1 后半（GET_KINFO 外部面与两种控制台）可拆成独立小节，降低单节记忆负荷。
- 三架构措辞: §3.4.3 已用「三支走同一个 trait 方法」点明共同语义，未用原句；若要严格对齐句式可补半句「寄存器方案各异」，不构成 finding。
- 悬空标签: `source 4`（§3.3 两处）、`push_span`（§3.3）、`resume_after_v1_decode`（§4.6）在切片内没有一句定义；可各补半句或给锚点。
- 构件声明: Ch3 的失败对照、小结与四个术语均在位；Ch4 的「失败覆盖」已显式声明不是失败对照，未见以别名保留声明「不需要」的构件。

SUBAGENT WORK END
