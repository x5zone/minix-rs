<!-- wf5 {"body_sha": "63fdbaaf944c8661b8e50127ce78bf7756dcd76d893c540688dbc20a9ccabbd6", "commit": "60fea1d2da4ab1e1947055cb938a63a038c8f26a", "dispatch": "ses_wf501bootoutline13readerf5c3ba58ef17", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r13-aefbbd5e/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r13", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §4.1 入口与调用链 — 直核接收链的终点在同一节里出现三种说法：讲什么写 `arch_boot_finish` → `store_boot_report`，表格写 `arch_boot_finish` → `establish_boot_dm`，§4.3A 止于 `arch_boot_finish`、§4.9 又说 `store_boot_report` 是直核落盘终点。 — 在 §4.1 固定一条完整链（如 `arch_boot_finish` → `store_boot_report` → `establish_boot_dm` → `jump_to_kmain`），其余节引用同一条链。 — 依据: code:§Ch4. 衔接声明, §4.1 入口与调用链
- [P2] §4.4 发送视图与接收构造 — “`BootReport<'_>` 到 `KernelInfo` 的两条构造路径”和“两条路径共用同一接收类型”与 §4.1/§4.9 冲突：直核落盘入口是 `store_boot_report`（`BootReport`），跨镜像才是 `store_kernel_info`（`KernelInfo`）。 — 改写为“两条接收路径”，分别标注落盘类型，并同步 §本质 的“统一落进 `KernelInfo`”一句。 — 依据: code:§Ch4. 衔接声明, §4.4 发送视图与接收构造
- [P2] §3.3 两张内存表与来源记录 — authority 被写成“三类来源”，把发送侧的构造（UEFI 写 `RamAuthority::UEFI`、直核传 `DTB`）与接收侧的解码（跨镜像只读信封 0/1）混在同一层，读者会以为 UEFI 通路可以绕开信封。 — 分两行：发送侧“UEFI 分类器写 UEFI / 直核实参 DTB”，接收侧“跨镜像只读信封 0/1 并拒绝其他值 / 直核用实参”。 — 依据: code:§Ch2. 四条不变量, §3.3 两张内存表与来源记录
- [P2] §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 — 标题与讲什么承诺“失败覆盖”，正文却把它整体推给设计 Ch4 与 §3.8 并声明“本节不展开”，设计 Ch4 衔接声明里的覆盖矩阵（四个几何条件由 QEMU 放行、halt 侧与 container invalid/DTB parse failed/无 `/memory` 由 fail-closed 与审阅兜底、三条可合成负例、DTB magic bad 由宿主谓词、bump 池重叠两条 halt 臂只靠审阅）在大纲里没有落点。 — 加一张“条件 / 放行或 halt / 覆盖手段（QEMU、宿主谓词、代码审阅）”表，或把标题改为“DTB 几何与模块摆放”并把覆盖条目移进 §4.9。 — 依据: code:§Ch4. 衔接声明, §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- [P2] §4.3 取件函数与两种来源 — 本节讲“取件与装载段解耦”，却没有规划设计 P-6 钉住的测试/生产分界（`load_segments_into_buffer` 只在测试里编译，生产用 `load_segments_into_phys_memory`，越界与低于 `buf_base` 的段各有夹具），正文容易把测试路径讲成生产路径。 — 在讲什么补一句生产/测试分界与两类夹具。 — 依据: code:§Ch3. 决策清单, §4.3 取件函数与两种来源
- [P3] §4.1 入口与调用链 — 本节在四字段之外又加了一段“U-Boot shim 准备段”和第二个“代码锚点（补）”，字段结构不统一。 — 把准备段并入“讲什么”，补充锚点并入唯一的“代码锚点”。
- [P3] §4.9 边界与归属 — 失败对照的指路在同一节混用 `Ch3.8` 与 `§3.8`（构件声明、§4.3A、审查也有 `Ch3.8`）。 — 统一为 `§3.8`。

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 对照: §本质 / 大纲原则
- §本质 / 大纲原则 OK — 对照: code:§Ch1. 核心抽象
- §构件声明 OK — 对照: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲
- §Ch3 大纲（设计决策） OK — 对照: code:§Ch3. 决策清单
- §3.1 OK — 对照: code:§Ch1. 核心抽象, fact:fact#F4
- §3.2 OK — 对照: code:§Ch3. 决策清单
- §3.3 OPEN — 依据: code:§Ch2. 四条不变量
- §3.4 OK — 对照: code:§Ch2. 四条不变量
- §3.5 OK — 对照: code:§Ch3. 决策清单
- §3.6 OK — 对照: code:§Ch3. 决策清单, fact:fact#F3
- §3.7 OK — 对照: code:§Ch2. 四条不变量
- §3.8 OK — 对照: code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — 对照: code:§Ch4. 衔接声明
- §4.1 OPEN — 依据: code:§Ch4. 衔接声明
- §4.2 OK — 对照: code:§Ch4. 衔接声明
- §4.3 OPEN — 依据: code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OPEN — 依据: code:§Ch4. 衔接声明
- §4.4 OPEN — 依据: code:§Ch4. 衔接声明
- §4.5 OK — 对照: code:§Ch4. 衔接声明
- §4.6 OK — 对照: code:§Ch1. 核心抽象
- §4.7 OK — 对照: fact:fact#F1, fact:fact#F2
- §4.8 OK — 对照: code:§Ch4. 衔接声明
- §4.9 OK — 对照: code:§Ch4. 衔接声明
- §审查 OK — 对照: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲

## Probes
- 盲重建: Ch3 由类型/所有权台账 → 内存表与来源 → bump 换手 → 取件 → 路径分组 → 门链 → 失败对照；Ch4 由入口链 → UEFI → 取件 → 直核准备 → 接收构造 → 落地区 → arena → C 对照 → DM → 边界。
- 盲重建分歧: 无；实际检验的依赖边 §3.7 → §3.8（门链先于失败对照）与 §3.4 → §4.6（换手理由先于 arena 代码）均成立。
- 读者问句: §3.5 先给两种 FileLoader 实现、§3.6 才给 3+2 路径表，但 §3.1 已点名 UEFI/U-Boot/直核三面，不构成依赖倒置；§4.4 的六个落地区要到 §4.5，§4.4 只需“落盘”概念。
- 结构判定: 节序合同成立；本轮问题集中在同一链条的多处说法不一致与一处失败覆盖承诺未落地，不在节序。

SUBAGENT WORK END
