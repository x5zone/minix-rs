<!-- wf5 {"body_sha": "a9bbdb2ec190d92f41627ebbbec67529d0683575f428ad280dbb99d40c9523df", "commit": "5317195407667e716a1c81cffe6026d8051273cc", "dispatch": "ses_wf501bootoutline20instrue1019c457993", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r20-89019303/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r20", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
# instructional-outline review — 01-boot-shim-bootstrap Ch3&&Ch4 大纲

## Findings
- [P2] §3.2 — 违反工作记忆负荷原则：§3.2.1 一节同时承担 D-I1–D-I4 定名、四类型分工、嵌套与权威、字段台账与 P-7/P-9 收窄，「学会什么」列七项，是全篇最重的一节。 — 拆成「类型分工与权威」「字段台账」「用户态读取面」三小节，P-7/P-9 归台账小节并同步更新 §3.3/§3.7/§3.8 的回指。 — 依据: §3.2, §本质 / 大纲原则
- [P3] §Ch3 大纲（设计决策） — 违反决策可追溯：章首声称覆盖 P-1–P-9，但正文只点名 P-2/P-5/P-6-A/P-6-B/P-7/P-8/P-9，P-1、P-3、P-4、P-6 无落点标记，读者无法逐条对账。 — 在各节首标编号，或在章首加一行 P→§ 对照。 — 依据: §Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- [P3] §3.7 — 违反概念闭合：validate_view 只在门链总述出现一次，未说明由哪道门调用、处于链中哪一环。 — 注明它是 validate_requiring_sources 内部按 authority 分级的辅助，或删去该句。 — 依据: §3.7, code:§Ch2. 四条不变量
- [P3] §4.7 — 违反锚点纪律：声称 D-I2/D-I3/D-I4 在 C 有语义落点却未给出落点，D-I1 又只写「无对应」，两组结论都不可核对。 — 逐条补 C 锚点，或统一写「无对应」并说明理由。 — 依据: §4.7, fact:fact#F2

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 对照 §本质 / 大纲原则、code:§Ch3. 决策清单、code:§Ch4. 衔接声明；两章分工与主线一致。
- §本质 / 大纲原则 OK — 对照 code:§Ch1. 核心抽象、code:§Ch2. 四条不变量；本质句给出收敛方向与类型边界，编号契约分清 D-I 与 I 两组。
- §构件声明 OK — 对照 §本质 / 大纲原则、code:§Ch3. 决策清单、code:§Ch4. 衔接声明；两章四项逐条具体，失败对照落点与设计章一致。
- §Ch3 大纲（设计决策） OK — 对照 code:§Ch3. 决策清单；P 编号指路问题见 [P3]。
- §3.1 OK — 对照 fact:fact#F4、code:§Ch1. 核心抽象；协议换代只说项目侧，C 侧 Multiboot/bootargs 边界明确。
- §3.2 OPEN — 依据: §本质 / 大纲原则、code:§Ch3. 决策清单；工作记忆负荷与 P-7/P-9 收窄。
- §3.3 OK — 对照 code:§Ch2. 四条不变量、fact:fact#F5；两张表、来源审计与权威过滤都有可检查问法，D-I2 的来源约束有落点。
- §3.4 OK — 对照 code:§Ch3. 决策清单、fact:pre；机制对象与机制标量的区分明确。
- §3.5 OK — 对照 code:§Ch3. 决策清单；P-6-A 的取件抽象与依赖方向有判断问法。
- §3.6 OK — 对照 code:§Ch3. 决策清单、fact:fact#F3；3+2 分组与三架构语义同一都点明。
- §3.7 OK — 对照 code:§Ch2. 四条不变量；D-I4 的门序、各门对象与「顺序≠互斥」的区分完整；validate_view 指路见 [P3]。
- §3.8 OK — 对照 code:§Ch2. 四条不变量；四类反例逐条对位 D-I1–D-I4 并给代码落点。
- §Ch4 大纲（实现） OK — 对照 code:§Ch4. 衔接声明；五条路径表与后续节的分工一致。
- §4.1 OK — 对照 code:§Ch4. 衔接声明、fact:fact#F3；两条接收链与 U-Boot 准备段的顺序都有落点。
- §4.2 OK — 对照 code:§Ch4. 衔接声明、fact:fact#F4；九个动作按实际顺序给出产出与归属。
- §4.3 OK — 对照 code:§Ch3. 决策清单；P-6/P-9 对应的取件两种实现与生产/测试分界清楚。
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 code:§Ch4. 衔接声明；几何/摆件/填表/发布顺序与失败覆盖表同设计衔接一致。
- §4.4 OK — 对照 code:§Ch1. 核心抽象、fact:fact#F1；wire 解码与直核深拷贝两条路径分清。
- §4.5 OK — 对照 code:§Ch3. 决策清单、fact:fact#F1；P-5 的六个落地区各有容量、写入者与消费字段。
- §4.6 OK — 对照 code:§Ch3. 决策清单、fact:pre；P-1 的 init/resume/BUMP_NEXT 三处续接可定位。
- §4.7 OK — 对照 fact:fact#F2、code:§Ch4. 衔接声明；C/Rust 接收点与 01/02/03 分工明确；D-I 落点问题见 [P3]。
- §4.8 OK — 对照 code:§Ch4. 衔接声明；只给概念入口与边界，不越界讲映射机制。
- §4.9 OK — 对照 code:§Ch4. 衔接声明、fact:fact#非主线；边界清单与三条内部边界条件完整。
- §审查 OK — 对照 §01-boot-shim-bootstrap、§本质 / 大纲原则；机械合同检查 PASS，三架构行与构件声明都在。

## Probes
- 前置缺口: §3.2.1 引用「`BootReport` 的九个交接字段」而未列清单，依赖 Ch1&&Ch2 已定义；若前章未列，本节无法对账。
- 最强结构风险: §4.4 使用「各 `.bss` store」早于 §4.5 的六区清单；仍可接受因为 §4.4 只要求区分 wire 解码与直核深拷贝两条接收路径，store 明细留到 §4.5。
- 三架构判定: §3.3 与 §3.6 两行都带具体结论，§3.6 明写「实现各异、语义同一」，不是「已检查」。

SUBAGENT WORK END
