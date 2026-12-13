<!-- wf5 {"body_sha": "24517536e30018cdcc45a9b56b59bb8baaf7d8a079934f9a7953ddad69a98b27", "commit": "e96b7238e642a61552c65c1179cc29bb9d97e1ee", "dispatch": "ses_wf501bootoutline23reader69a2d9addbe5", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r23-31da8c13/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r23", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §3.2 — §3.2.1 的括注把 `KernelInfo` 的构造统一写成「由接收侧从已解码落盘的切片直接构造」，与 §4.4 的两路构造不一致：直核通路没有 wire，是 `BootReport` 深拷贝落进 `.bss` 后构造。 — 改成「由接收侧从已落盘的切片（跨镜像由 wire 解码，直核由 `BootReport` 深拷贝）构造」，或补一句直核的构造来源。 — 依据: §4.4, code:§Ch1. 核心抽象

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 依据: §本质 / 大纲原则, code:§01-design.v4 — 引导交接载荷（2026-11-21 重写轴）；最强结构风险是 §4.1 的调用链一旦错，§4.2–§4.9 的落位全部连带错；仍成立因为 §4.2 的九动作、§4.3A 的发布序与 §4.6 的换手位置在 EBS 前后与成对校验位置上互相印证。
- §本质 / 大纲原则 OK — 依据: code:§Ch1. 核心抽象, code:§Ch2. 四条不变量；把 01 定义为把一次性输入收敛成可校验静态快照，并显式区分设计侧 D-I1–D-I4 与接收侧 I1–I4 的同号不同义。
- §构件声明 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明；四项逐条成立：章首第一句给章角色、小结理由可核对、术语候选两章各 4 条且逐条有「为何」、失败对照只标在 Ch3（Ch4 行明写「无」）。
- §Ch3 大纲（设计决策） OK — 依据: code:§Ch3. 决策清单；P-1–P-9（含 P-6-A/P-6-B）每条都有落点，落点表与各节展开一致。
- §3.1 OK — 依据: fact:fact#F1, fact:fact#F4, code:§Ch4. 衔接声明；i386 的 Multiboot 与 earm 的 bootargs 是 C 事实，UEFI/U-Boot 只作项目侧事实，换代不改写 C 侧。
- §3.2 OK — 依据: code:§Ch1. 核心抽象, fact:fact#F1, code:§Ch3. 决策清单；四类型分工、D-I1–D-I4 定名、字段台账与 P-7/P-8/P-9 都有落点；一条括注问题记为 P3（见 Findings），不阻断。
- §3.3 OK — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单, fact:fact#F5；两张表的消费语义、`SourceRecord`、authority 三来源与 tag 1 都齐，三架构行点明投影不同而来源审计语义同一。
- §3.4 OK — 依据: code:§Ch3. 决策清单, §3.2；换手是所有权问题，机制对象不进 wire、标量进 wire 的区分与 D-I3 的边界都清楚。
- §3.5 OK — 依据: code:§Ch3. 决策清单, §3.2；`FileBytes` 不用 `Cow` 的理由落在 `to_mut`/`make_mut`/`From` 的静默堆拷贝，依赖方向单向。
- §3.6 OK — 依据: code:§Ch3. 决策清单, §3.5, fact:fact#F3；3+2 分组、五条路径名与「实现各异、语义同一」都在，直核形态的 FW_PAYLOAD 标注只落在对应行。
- §3.7 OK — 依据: code:§Ch2. 四条不变量, §3.3, §3.4；门链五道、每道检查对象、顺序≠互斥、`check_boot_postconditions` 属建表前成对门都写了。
- §3.8 OK — 依据: code:§Ch2. 四条不变量, §3.2, §3.7；四类反例逐条对位 D-I1–D-I4 并各带代码落点，失败对照只在 Ch3。
- §Ch4 大纲（实现） OK — 依据: code:§Ch4. 衔接声明, fact:fact#F3；五条发送侧的入口/取件/交接/异常出口与 §4.1–§4.9 的展开一一对应。
- §4.1 OK — 依据: §3.6, code:§Ch4. 衔接声明, fact:fact#F1；两段接收链与五条发送入口齐全，`resume_additive` 四步顺序在此给出，U-Boot 准备段顺序与 fail-closed 都写了。
- §4.2 OK — 依据: code:§Ch4. 衔接声明, §4.1；九动作顺序、取数函数与 `fill_*` 提交的两层关系、EBS 后两项校验与 01/02 归属都有。
- §4.3 OK — 依据: code:§Ch3. 决策清单, §3.5；取件/装载解耦、生产用 `phys_memory` 与测试专用 buffer、P-9 模块长度裁剪都在，差异表回指 §3.5。
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 依据: code:§Ch4. 衔接声明, §4.1；几何→摆件→填表→发布顺序与覆盖表逐条对得上衔接声明，并声明本节的失败覆盖不是 §3.8 的不变量对照。
- §4.4 OK — 依据: code:§Ch1. 核心抽象, §4.1；直核 `BootReport` 深拷贝与跨镜像已校验快照两路构造分清，wire/arena 只是发送侧来源，直核没有 wire。
- §4.5 OK — 依据: §4.4, code:§Ch4. 衔接声明；六个 store 加伴生名字池，容量/写入者/消费字段/为何必须落地四项齐全，锚点覆盖 `globals.rs` 各 store。
- §4.6 OK — 依据: §3.4, §4.1；换手唯一点、02 patch 运行期标量、`BUMP_NEXT` 续接与续接前已完成成对校验都写了，理由回指 §3.4 不重述。
- §4.7 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, code:§Ch4. 衔接声明；`kmain` 是 C 接收点、`cstart` 归 03、`pre_init`/`head.S` 的 01/02 分工与两组不变量对照都在。
- §4.8 OK — 依据: code:§Ch4. 衔接声明, §4.1；只给 DM 概念入口并明确建立/粒度/页表内容归 02，不展开映射机制。
- §4.9 OK — 依据: §4.7, §3.8, code:§Ch4. 衔接声明；边界与归属收束全章，失败形态回指 §3.8，三条 01 内部边界条件明确。
- §审查 OK — 依据: §构件声明, code:§Ch4. 衔接声明；3/3、`HARD-REJECTIONS: 0`、`INPUT-SHA256` 与 R-14 冻结条件都在，自检项逐条可核对（机械门 `outline-contract-check` PASS）。

## Probes
- 盲重建: Ch3 重建为 边界（§3.1）→ 不变量/类型/参数（§3.2）→ 内存表与权威（§3.3）→ 换手（§3.4）→ 取件（§3.5）→ 3+2 路径（§3.6）→ 门链（§3.7）→ 失败对照（§3.8）；Ch4 重建为 入口/链（§4.1）→ UEFI 九动作（§4.2）→ 取件（§4.3）→ 直核准备（§4.3A）→ 接收构造（§4.4）→ 六落地区（§4.5）→ arena 换手（§4.6）→ C 对照（§4.7）→ DM 入口（§4.8）→ 边界（§4.9）。
- 依赖边: §3.2 → §3.8（不变量先定名、失败对照后按名对位）与 §4.1 → §4.6（`resume_additive` 四步顺序只在 §4.1 给出）；两条边都按实际顺序成立。
- 分叉后果: 无；两条受检依赖边都满足，未出现「先使用、后定义」。
- 盲重建分歧: 无；曾疑 §4.4/§4.5 先后，核对后判 §4.4 → §4.5 正确（先讲落盘机制再列六个 store，§4.4 只用概念名）。
- 读者问句: 逐节过完无依赖后置实例；最接近的是 §3.1 的「五条路径见 §3.6」，但 §3.1 的学会什么不依赖路径名单，属指路不属依赖。
- 越界: 无新增；§4.8 只有 DM 概念入口且明确归 02，§4.3A 的失败覆盖已声明不是 §3.8 的不变量对照，§4.7 的 `cstart` 只作边界锚点。
- 可删句: 未发现可删而信息不丢的句子；§4.1 与 §4.6 对 `resume_additive` 互相指路但不重复内容（顺序只在 §4.1）。

SUBAGENT WORK END
