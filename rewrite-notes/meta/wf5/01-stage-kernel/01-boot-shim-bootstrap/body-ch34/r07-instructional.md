<!-- wf5 {"body_sha": "22c488eb74f734996ca876d6797a4601c0c92ec01ecb493db91ae6a337f18e16", "commit": "e591782b97a5a0be748c17b73426175a43a0bfe9", "dispatch": "ses_wf501bootbodych307instrud1b1dd5eabfd", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r07-96c4ff36/artifact/body-ch34-dd11c06d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r07-96c4ff36/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r07", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings

- [P2] §3 — 章首在 §3.1 前连给标题拆解、两套 I1–I4 编号契约与四类型边界三段元信息，读者尚未进入任何一节就要同时记住四类型、两套路径分类和两组不变量编号。最小修法: 只留角色段加一句路线，类型边界移到 §3.2 的类型表后，编号契约压成一句指向 §3.7。依据: outline-ch34:§构件声明, §3.2
- [P2] §3.1 — 「三条 v1 路径」「两个直核面」「五条路径」从本节起当作已知术语使用，但路径清单与 v1 的定义到 §3.6/§3.2.3 才出现。最小修法: 在首次使用处给一行定义（v1 = 两条 UEFI 产线 + riscv64 U-Boot shim；直核面 = riscv64/aarch64 bootface），或把 §3.6 路径表前移作索引。依据: §3.2, §3.6
- [P2] §3.2 — §3.2.2 把 22 个退场字段的台账、GET_KINFO 外部面收窄与参数表分歧混成一节，读者要在一节内换三次上下文；按大纲字段台账属 §3.2.1、参数对照才属 §3.2.2。最小修法: 退场表与 GET_KINFO/控制台段落归回 §3.2.1，§3.2.2 只留参数语义并改回大纲标题。依据: outline-ch34:§3.2
- [P2] §3.2 — 参数分歧标称「十条」，表外又单列前导空白与 cttyline/cttybaud 两处可观察差异，实际十二处；`[ARCH: ...十条可观察分歧见本节]` 标签随之失真。最小修法: 两处并入表内作第 11、12 行并统一改「十二处」，或明写「表内十处 + 另两处单列，合计十二处」并保留标签指主表。依据: outline-ch34:§3.2, code:§Ch3. 决策清单
- [P3] §3.3 — 「投影前还有三道必须写明的判据」后实际列了四项（reg 长度、Virtual tag、UefiExcluded 例外、[ARCH] 页对齐差异），紧接又说「另一条三架构差异」，数目对不上。最小修法: 把 [ARCH] 一句移出判据列表另起一段，或把「三道」改为「几条」。
- [P1] §4.3A — 「摆件」是 placement 的直译/生造（中文里「摆件」指摆设物件，不指摆放动作），读者会理解成装饰物而不是模块摆放。最小修法: 改用大纲的「模块摆放」：「bump 与摆件」→「bump 与模块摆放」，「几何 → 摆件 → 填表 → 发布」→「几何 → 摆放 → 填表 → 发布」。依据: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- [P3] §4.4 — `kern_stack_top` 的「两个 Rust 侧对象 / 收口填充 / 清零语义」三种含义挤在同一段，读者一次要记两个栈顶名和三组结论。最小修法: 拆成三条列表项，每条一句。

## Verdicts

- §3 OPEN — 依据: outline-ch34:§构件声明, §3.2
- §3.1 OPEN — 依据: §3.2, §3.6
- §3.2 OPEN — 依据: outline-ch34:§3.2, code:§Ch3. 决策清单
- §3.3 OK — 对照 outline-ch34:§3.3, fact:fact#F5
- §3.4 OK — 对照 outline-ch34:§3.4, code:§Ch4. 衔接声明
- §3.5 OK — 对照 outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — 对照 outline-ch34:§3.6
- §3.7 OK — 对照 outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1
- §4.2 OK — 对照 outline-ch34:§4.2
- §4.3 OK — 对照 outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OPEN — 依据: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — 对照 outline-ch34:§4.4, code:§Ch4. 衔接声明
- §4.5 OK — 对照 outline-ch34:§4.5
- §4.6 OK — 对照 outline-ch34:§4.6
- §4.7 OK — 对照 outline-ch34:§4.7, fact:fact#F2
- §4.8 OK — 对照 outline-ch34:§4.8
- §4.9 OK — 对照 outline-ch34:§4.9

## Probes

- 概念主线: BootStorage/BootReport（发送视图）→ BootHandoffV1（wire）→ arena 固定分区 → 接收侧 `.bss` 落地区 → KernelInfo；分配器链是 bump 游标 init → 信封标量 → resume。
- 引入顺序: 路径分类（§3.6）晚于 §3.1–§3.5 的多次使用；v1 术语到 §3.2.3 才定义。
- 工作记忆: 峰值在 §3.2（类型表 + 22 字段退场账 + wire 布局 + 参数十/十二处）与 §4.4–§4.6；五行主线和表格是现有的减负手段。
- 章末掌握物: §3.8 回收四个设计决策与四类失败；§4.9 回收五路径 → 六落地区 → 两接收链，两处都可自检。
- 悬空概念: `kernel_boot_stack_top` 只在 §4.4 出现一次；`StartupObjects`/`startup_objects` 只作为已删字段出现；PMM、BKL 是未展开的缩写。
- 三架构点明: §3.3 与 §3.6 有「实现各异、语义同一」原文；§3.4.3 以「三支走同一个 trait 方法」点明共同语义，未用原句，不判堆细节。
- 结构判定: 20 个位置齐全；§3.2 下的 §3.2.3/§3.2.3.1/§3.2.4 是 verdict 清单未单列的子节，随 §3.2 一并判。
- 节序建议: 参数表独立成节；§3.6 路径表前移作索引。
- 未落地前置: §3.1 的「三条 v1 路径」在 §3.2.3/§3.6 才有定义。
- 可删句: §4.6 对 arena 的重述可换成回指 §3.1。

SUBAGENT WORK END
