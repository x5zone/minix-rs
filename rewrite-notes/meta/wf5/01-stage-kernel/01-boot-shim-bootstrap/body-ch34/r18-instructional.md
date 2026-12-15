<!-- wf5 {"body_sha": "e755d037ef7a6142876814aae09b7ac977c3fc8f4128d6f45572a13936d10653", "commit": "73ea1778377849db121dd8ca2adc605a1b2e4fe4", "dispatch": "ses_wf501bootbodych318instruba51fd5ccb4c", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r18-cbeeb36c/artifact/body-ch34-29b86800.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r18-cbeeb36c/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r18", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings

- [P2] §3.4 — `freepde_start 的旧 wire 名` 被当字段名用在标题、表格和正文里，却从未解析成真实标识符（同处括注只是把 `freepde_start` 再说一遍），读者无法知道它指哪个字段。 — 改成真实名字：`freepde_start`（wire/`KernelInfo` 侧同名字段，已删除），并同步 §3.4 内其余四处同词（含小节标题与表格）。 依据: outline-ch34:§3.4

## Verdicts

- §3 OK — code:§Ch3. 决策清单, outline-ch34:§3.1
- §3.1 OK — outline-ch34:§3.1, code:§Ch3. 决策清单
- §3.2 OK — outline-ch34:§3.2, fact:fact#F1
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.5 OK — outline-ch34:§3.5, code:§Ch4. 衔接声明
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.3 OK — outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — outline-ch34:§4.5, code:§Ch1. 核心抽象
- §4.6 OK — outline-ch34:§4.6, code:§Ch4. 衔接声明
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明
- §3.4 OPEN — 依据: outline-ch34:§3.4
- §3.4 RESOLVED — F-13dc838ffa95 — "换手由一次初始化、两次引导侧 `PT_ALLOC` 注册"
- §3.4 RESOLVED — F-3adebfbd043c — "这里用一对起止符号而不是单一起点"
- §4.2 RESOLVED — F-a0634ab926c9 — "顺序上有三条硬边界：序列化在 EBS 之前（动作 7 早于动作 8）"

## Probes

- 未落地前置: §3.4 的分配器换手段首次用 `PT_ALLOC`/`PT_FREE` 时没有一句定义（它们是 os/arch/src/arch/pt_alloc.rs 的注册静态槽），定义性说明要到 §4.6；同节开头的 `BootAlloc::resume` 也在 §4.6 才立名
- 新概念依赖: 类型（§3.2）→ 两张表与来源（§3.3）→ 换手（§3.4）→ 取件（§3.5）→ 五条路径（§3.6）→ 门链（§3.7）→ 失败对照（§3.8）；Ch4 按入口 → 动作 → 取件 → 直核 → 视图/构造 → 落地区 → 换手 → C 对照 → DM → 边界展开，无前置倒置
- 结构判定: Ch3 节序与大纲 §3.1–§3.8 一一同序；Ch4 节序与大纲 §4.1–§4.9 同序（直核辅助面一节位于取件与发送视图之间，与大纲一致）；五条路径、六个落地区、九个动作的计数在 §3.1、§3.6、§4.1、§4.2、§4.5 之间一致
- 三架构对照: §3.3 与 §3.6 都点明「实现各异、语义同一」；§3.4 的架构专用名表先给共同语义（三架构都走 `Paging::inherit_supervisor_half`）再列 TTBR/CR3/satp，§4.1 的入口寄存器表先说「都只传 arena 基址一个数」再列 rbx/x0/a0，不是只堆三种机制
- 回读: §3.2 的字段台账里，23 字段退场表与「现役 10 个语义字段」两套计数相邻出现，读表需先分清「退场字段表」与「现役字段数」两个口径

SUBAGENT WORK END
