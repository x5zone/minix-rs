<!-- wf5 {"body_sha": "d94f8a08c983f62e34adea61868b835757020fdbff5ed343a89e96aa03bc6d7f", "commit": "ff2bf3e1ffa0a9b8e017b11e8bfb6b7f4d6059d0", "dispatch": "ses_wf501bootoutline01readere61da100a3dc", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r01-4fb70d2c/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r01", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "601c4a3bc94323beae1d5763c532457b75efb85195bd311433c0c4ad535ee128", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 — 全篇 P 编号与设计 §Ch3 决策清单不一致：设计只有 P-1–P-8（含 P-6-A/P-6-B），大纲却写 P-1–P-10，并在 §3.2/§3.4 使用 P-9、P-10、P-6 的错位归属，读者无法把决策对回上游。 — 统一改用设计 P-1–P-8；若确有新增决策，先在设计登记并标 [ARCH]，删除 P-9/P-10。 — 依据: code:§Ch3. 决策清单, §构件声明
- [P1] §本质 / 大纲原则 — 第 5 行把 leg 直译成禁用词 `腿`（“跨镜像腿/直核腿”），命中 SL-12 的 P1 禁用词。 — 改为“跨镜像通路/直核通路”（或出口/通道）。 — 依据: §本质 / 大纲原则, §3.6
- [P2] §本质 / 大纲原则 — 本大纲把设计侧不变量写成 I1–I4，而设计用 D-I1–D-I4、正文 §1.2 已用 I1–I4；三套同号，§3.8 又裸用 I1–I4，读者无法区分。 — 统一写 D-I1–D-I4（或“设计 I1–I4（D-I）”）。 — 依据: code:§Ch2. 四条不变量, §本质 / 大纲原则
- [P1] §构件声明 — 术语候选“arena：跨镜像腿一次性交接区”使用禁用词 `腿`。 — 改为“跨镜像通路一次性交接区”。 — 依据: §构件声明, §本质 / 大纲原则
- [P1] §构件声明 — Ch3 小结核心理由称“P-1–P-10 的决策”，设计只有 P-1–P-8（含 P-6-A/P-6-B）；小结理由不可核对，命中构件声明 HARD。 — 改为“P-1–P-8（含 P-6-A/P-6-B）”或补齐设计。 — 依据: code:§Ch3. 决策清单, §构件声明
- [P1] §3.1 — “跨镜像腿/直核腿”两处使用禁用词 `腿`。 — 改为“跨镜像通路/直核通路”。 — 依据: §3.1, §3.6
- [P0] §3.2 — §3.2.1 写“按 P-9，GET_KINFO 只保留五个 used 字段 + 两个 C 布局占位”，与设计 P-7（五个字段 + 一个 4 B `_padding`，共 32 B）及 `KinfoStruct`（只有 `_padding`）矛盾；P-9/P-10 在设计中不存在（应为 P-7/P-8）。 — 改 P-9→P-7、P-10→P-8，写“五个字段 + 一个 4 B `_padding`（零值）”，并补 user_sp 固定为 USER_STACK_TOP。 — 依据: code:§Ch3. 决策清单
- [P1] §3.2 — 代码锚点没有 C `kinfo_t` 的定义，`KinfoStruct` 只是收窄后的 Rust 载荷；无法支持“C `kinfo_t` 的每个字段去哪”的台账，命中 H2。 — 补 `minix3/minix/include/minix/param.h:kinfo_t`（或 `fact#F1`）到代码锚点。 — 依据: fact:fact#F1, code:§Ch1. 核心抽象
- [P3] §3.2 — 教学要点写“台帐三列”，应为“台账三列”。 — 改“台帐”为“台账”。 — 依据: §3.2
- [P1] §3.3 — “混合来源腿”使用禁用词 `腿`。 — 改为“混合来源通路”。 — 依据: §3.3, §3.6
- [P1] §3.3 — 只讲“未预过滤/authority 过滤”，漏掉 D-I2 的 `reg` 长度拒绝、`/memory` 与 C `add_memmap` 的 roundup/rounddown 差异（[ARCH]）以及 P-2 的“来源身份≠RAM 权威”；§3.3 的 I2 教学不完整，设计契约未兑现。 — 在讲什么/学会什么补这三项，并给 [ARCH] 行。 — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单, fact:fact#F5
- [P2] §3.4 — 把分配器换手归 P-6；设计 P-6 是五条路径收敛（差异在取件来源），没有分配器所有权内容，`学会什么`要求解释“P-6 如何成为分配器所有权问题”无法从设计核对。 — 改引 D-I3/P-1（wire 标量），或明确这节是交接字段而非 P-6。 — 依据: code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- [P3] §3.5 — 讲什么包含 `FileBytes` 的借用/复制，但代码锚点只有 `FileLoader`/`UefiFileLoader`；补 `os/boot-shim/src/loader.rs:FileBytes`。 — 在代码锚点补 `FileBytes`。 — 依据: §3.5
- [P1] §3.6 — “U-Boot shim 腿/文件腿/直核腿”三处使用禁用词 `腿`。 — 改为“U-Boot shim 通路/文件通路/直核通路”。 — 依据: §3.6, §本质 / 大纲原则
- [P2] §3.6 — 代码锚点只有 `FileLoader` 与 `run_self_boot`，不足以支撑“说出五条路径的名字与 3+2 分组”；缺 UEFI×2 与 U-Boot shim 的入口锚点。 — 补 `prepare_and_enter_kernel_image`、`uboot_main`（或五路径表）。 — 依据: code:§Ch3. 决策清单, §3.6
- [P1] §4.1 — “文件腿/直核腿/哪条腿/按腿分组”使用禁用词 `腿`。 — 改为“文件通路/直核通路”。 — 依据: §4.1, §3.6
- [P2] §4.1 — 说“沿用 §3.5/§3.6 的‘文件腿/直核腿’分类”，但 §3.5 只讲 `FileLoader` 取件抽象，未建立“文件腿”这一分类；读者回看 §3.5 找不到该术语。 — 把分类来源限定为 §3.6，或先在 §3.5 定义。 — 依据: §4.1, §3.6
- [P1] §4.3 — 代码锚点 `os/boot-shim/src/loader.rs:load_kernel_with_loader` 在源码中不存在，实际是 `load_kernel_with_loader_gated`；讲什么也用了旧名，命中 H2。 — 改锚点与讲什么为 `load_kernel_with_loader_gated`。 — 依据: code:§Ch4. 衔接声明, §4.3
- [P1] §4.4 — “跨镜像腿/直核腿”三处使用禁用词 `腿`。 — 改为“跨镜像通路/直核通路”。 — 依据: §4.4, §3.6
- [P2] §4.5 — 只锚 `MEMMAP_REGION_STORE` 与 `land_and_store`，六个 store 的容量/写入者/消费字段没有对应锚点，无法支撑“某字段该落哪个 store、容量不够为什么 fail-closed”。 — 补其余五个 store 或 `os/kernel/src/globals.rs` 文件级锚点。 — 依据: code:§Ch1. 核心抽象, code:§Ch4. 衔接声明
- [P3] §4.6 — 同一概念混用“交棒点”与“换手”；统一用构件声明的“换手”。 — 把“交棒点”改为“换手点”。 — 依据: §4.6
- [P1] §4.7 — “直核腿/跨镜像腿”使用禁用词 `腿`，“设计 Ch4 的接缝”使用禁用词 `接缝`。 — 改为“直核通路/跨镜像通路”“设计 Ch4 的衔接”。 — 依据: §4.7, §本质 / 大纲原则
- [P3] §4.8 — 标题与讲什么首用“Direct Map”未给中文；建议“直接映射（Direct Map）”。 — 首次出现处补中文。 — 依据: §4.8
- [P1] §4.9 — “跨镜像腿/直核腿”使用禁用词 `腿`。 — 改为“跨镜像通路/直核通路”。 — 依据: §4.9, §3.6
- [P2] §审查 — 自检称“各节锚点支持学会什么”，但 §3.2 缺 C `kinfo_t`、§4.3 锚点不存在、§4.5 只锚一个 store；自检与正文不符。 — 修完上述锚点后重写自检，并逐节核对。 — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明

盲重建分歧: §3.2 — 我重建的 GET_KINFO 收窄是五个字段 + 一个 4 B `_padding`（设计 P-7），大纲写成“两个 C 布局占位”。

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OPEN — 依据: code:§Ch3. 决策清单, §构件声明
- §本质 / 大纲原则 OPEN — 依据: §本质 / 大纲原则, code:§Ch2. 四条不变量
- §构件声明 OPEN — 依据: §构件声明, code:§Ch3. 决策清单
- §Ch3 大纲（设计决策） OK — 依据: code:§Ch3. 决策清单, code:§Ch2. 四条不变量；章级决策弧线成立，节级阻断见 §3.2/§3.3/§3.4
- §3.1 OPEN — 依据: §3.1, §3.6
- §3.2 OPEN — 依据: code:§Ch3. 决策清单, fact:fact#F1
- §3.3 OPEN — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.4 OPEN — 依据: code:§Ch3. 决策清单, code:§Ch2. 四条不变量
- §3.5 OK — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明；P3 记录项不影响结构
- §3.6 OPEN — 依据: code:§Ch3. 决策清单, §3.6
- §3.7 OK — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §3.8 OK — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §Ch4 大纲（实现） OK — 依据: code:§Ch4. 衔接声明, code:§Ch3. 决策清单；章级实现弧线成立，节级阻断见 §4.3/§4.5
- §4.1 OPEN — 依据: §4.1, §3.6
- §4.2 OK — 依据: code:§Ch4. 衔接声明
- §4.3 OPEN — 依据: code:§Ch4. 衔接声明, §4.3
- §4.4 OPEN — 依据: §4.4, §3.6
- §4.5 OPEN — 依据: code:§Ch1. 核心抽象, code:§Ch4. 衔接声明
- §4.6 OK — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明；P3 记录项不影响结构
- §4.7 OPEN — 依据: §4.7, §本质 / 大纲原则
- §4.8 OK — 依据: code:§Ch4. 衔接声明, code:§Ch3. 决策清单；P3 记录项不影响结构
- §4.9 OPEN — 依据: §4.9, §3.6
- §审查 OPEN — 依据: §审查, code:§Ch3. 决策清单

## Probes
- 盲重建: Ch3 边界→四类型/台账→两表与来源→分配器换手→取件→五路径→门链→失败对照；Ch4 入口链→UEFI 九动作→取件→收发构造→六落地区→arena→C 对照→DM→边界。
- 依赖边: Ch3.3 → Ch3.7（来源/authority 必须先于门链）；Ch3.6 → Ch4.1（五路径先于入口链）。
- 结构判定: 节序无倒置；主要风险在 §3.2 的字段台账、P 编号与术语，不在节序。
- 最强结构风险: §3.2 → §3.3 → §3.7 的“台账-来源-门链”依赖最长；仍成立，因为每节先给类型/字段，再给校验链。
- 读者问句 §3.6: 读到这里我还不知道五条路径的名字，要到 §4.1/§4.2 才给；这是同章展开，不构成倒置。
- 读者问句 §4.5: 读到这里我以为已经知道六个落地区，但 §4.4 只讲了 landing store 的存在；§4.5 才列清单，顺序可接受。
- 越界检查: §4.8 只把 DM 作为 02 的边界锚点，未展开映射；未发现 02/03 机制越界。
- 回读: §3.4 的“P-6 分配器换手”回读设计 P-6 找不到对应理由；见 §3.4 finding。

SUBAGENT WORK END
