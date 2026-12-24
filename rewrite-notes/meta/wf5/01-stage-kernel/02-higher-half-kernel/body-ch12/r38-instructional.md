<!-- wf5 {"body_sha": "b5033efbc51118ad4afd2046d5d84cba7f80f4008d3036d29baba263ad9ede4f", "commit": "6d5e9b2d9bc8f69385660c5a2d2bf3f9abf89d94", "dispatch": "ses_wf502highebodych138instrucd9760056de3", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r38-3e2c11d8/artifact/body-ch12-f3f74654.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r38-3e2c11d8/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r38", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.3 — “镜像尾派生的栈顶”首次出现时没有指路，直到 §2.5 才以 `kern_virt_base + kern_size` 说明 — 在该短语后补“（见 §2.5）” — 依据: §1.3, outline-ch12:§1.0
- [P3] §2.8 — 小结标题把全篇核心术语“四时刻”写成“四段”，并把“链接”换成“布局” — 标题改为“C 的链接、装载、映射、进入四个时刻” — 依据: §2.8, outline-ch12:§2.8

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）, outline-ch12:§构件声明；章首段给出本篇总问题，并交代只给四时刻模型与 J1–J4。
- §1.0 OK — 对照 outline-ch12:§1.0；两条前置基础与本章路线清楚，没有提前展开链接脚本细节。
- §1.1 OK — 对照 outline-ch12:§1.1, fact:fact#F1；术语先定义，四时刻表与因果链完整，符号值与可访问地址的区分明确。
- §1.2 OK — 对照 outline-ch12:§1.0, fact:fact#F3；J1–J4 判据与破坏后的第一现场齐全，静态与运行期性质划分清楚。
- §1.3 OK — 对照 outline-ch12:§1.0, outline-ch12:§Ch3（不在本篇）；范围归属与 01/03 衔接完整（指路 P3 见 Findings）。
- §1.4 OK — 对照 outline-ch12:§1.2；回收四时刻与 J1–J4，并指向 Ch2 的 C 落点，未引入新事实。
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）；章首段承接 Ch1，并交代为 Ch3 提供 C 事实。
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）；小节导航与缺号说明清楚，节序偏离有明示理由。
- §2.1 OK — 对照 outline-ch12:§2.1, fact:fact#F1；双基址、`AT()` 两种写法对照与分组边界讲透。
- §2.2 OK — 对照 outline-ch12:§2.2, fact:fact#F4；筛选、读入目标、对账三步与 `LOADADDR` 对账桥完整。
- §2.2A 两段式布局：unpaged 段与高半段 OK — 对照 outline-ch12:§2.1, outline-ch12:§2.2；改名规则、两套命名机制与 ARM32 差异对照清楚，对照段有共同语义句。
- §2.3 OK — 对照 outline-ch12:§2.4, outline-ch12:§2.3；入口约定、换栈与跳转的两种寻址讲透，ARM32 对照点明分工相同。
- §2.4 OK — 对照 outline-ch12:§2.3, fact:fact#F3；建表五步、位常量表与次序理由完整，概念首次出现均有定义。
- §2.5 OK — 对照 outline-ch12:§2.3；三处证据判定栈落点，J2 后半与 bootstrap 区间交代清楚。
- §2.7 OK — 对照 outline-ch12:§2.7；先讲共同语义再列差异表，明确“语义同一”。
- §2.8 OK — 对照 outline-ch12:§2.8；四时刻回收、J1–J4 索引与架构差异收束完整（标题措辞 P3 见 Findings）。

## Probes
- 未落地前置: §2.4 / minix3/minix/kernel/arch/i386/pre_init.c:get_parameters — 内存图收集与已分配区间切除先于建表的调用序只在 01 篇交代，本章依赖该结论但未复述其最小模型。
- 三架构对照: §2.2A 的 ARM32 差异小节以“结构相同/VMA-LMA 分组原则相同”点明共同语义，§2.3 以“分工相同”、§2.7 以“两架构语义同一/表列指令各异，语义同一”点明，均有共同语义句。
- 结构判定: Ch1 按四时刻→J1–J4→范围→小结；Ch2 按控制流先入口后映射，与 outline-ch12:§Ch2 大纲的映射→入口次序不同但 §2.0 已说明理由，前向引用均有落点。
- 依赖图: §1.1 四时刻 → §1.2 J1–J4 → §2.1 VMA/LMA/AT() → §2.2 PT_LOAD/LOADADDR → §2.2A unpaged 分组 → §2.3 入口与换栈 → §2.4 建表五步 → §2.5 栈落点 → §2.7 ARM32 对照 → §2.8 回收；新概念均在首次出现处定义。
- 可删句: 未发现主线外的整段可删内容；§2.0 的缺号说明可保留作导航。

SUBAGENT WORK END
