<!-- wf5 {"body_sha": "5434b6bfe70b47219d5e7ad949b3cbba06f45e36f75fbeb7dad65229679e3db8", "commit": "4c0c6ef0cda70d686994bb6a4014d5a3f966df28", "dispatch": "ses_wf501bootoutline16reader6999a9331a3f", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r16-86f882ed/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r16", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P3] §4.5 — 代码锚点只给文件路径 `os/kernel/src/globals.rs`，没有落到具体符号，六个 store 与容量的断言无法按锚点逐条核对 — 把锚点写成 `os/kernel/src/globals.rs:RESERVED_REGION_STORE`（或逐一列出六个 store 符号） — 依据: §4.5, §01-boot-shim-bootstrap — Ch3&&Ch4 大纲
- [P3] §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 — 准备段序列写 `fdt_table_pa` / `table_magic_ok` 与 `bump_alloc_pages` × 3 → `place_modules`，漏掉其间的 `select_boot_table` 和 `init_boot_pt_alloc`，与本节锚点列出的符号及代码实际顺序不一致，照序列复述会少两道步骤 — 在 `fdt_table_pa` 与 `table_magic_ok` 之间补 `select_boot_table`，在 `bump_alloc_pages` × 3 之后补 `init_boot_pt_alloc` — 依据: §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, §01-boot-shim-bootstrap — Ch3&&Ch4 大纲

## Verdicts

- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch1. 核心抽象
- §构件声明 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- §Ch3 大纲（设计决策） OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch3. 决策清单
- §3.1 OK — §3.1, fact:fact#F4
- §3.2 OK — §3.2, code:§Ch3. 决策清单
- §3.3 OK — §3.3, code:§Ch2. 四条不变量
- §3.4 OK — §3.4, code:§Ch4. 衔接声明
- §3.5 OK — §3.5, code:§Ch3. 决策清单
- §3.6 OK — §3.6, code:§Ch3. 决策清单
- §3.7 OK — §3.7, code:§Ch2. 四条不变量
- §3.8 OK — §3.8, code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch4. 衔接声明
- §4.1 OK — §4.1, code:§Ch4. 衔接声明
- §4.2 OK — §4.2, code:§Ch4. 衔接声明
- §4.3 OK — §4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — §4.4, §4.5
- §4.5 OK — §4.5, code:§Ch3. 决策清单
- §4.6 OK — §4.6, §3.4
- §4.7 OK — §4.7, fact:fact#F1
- §4.8 OK — §4.8, code:§Ch4. 衔接声明
- §4.9 OK — §4.9, §3.8
- §审查 OK — §审查, §01-boot-shim-bootstrap — Ch3&&Ch4 大纲

## Probes

- 盲重建: 只按本质（引导侧一次性输入收敛为可校验的静态快照：wire/BootReport → KernelInfo）与各节「学会什么」重建：Ch3 = 语义边界 → 类型分工/不变量 → 参数规约 → 内存表与来源 → 换手 → 取件 → 五路 → 门链 → 失败对照；Ch4 = 入口/调用链 → UEFI 九动作 → 取件 → 直核准备 → 发送视图/接收构造 → 六个落地区 → arena/换手 → C 对照 → DM 概念入口 → 边界。与实际节序一致。
- 依赖边: Ch3.2.1 → Ch3.8（D-I1–D-I4 在 §3.2.1 定名、§3.8 按名对位；§3.7 的门链同样是 §3.8 的前置）。
- 分叉: §4.4 使用 landing store 而 §4.5 才定义；§4.1 提到 §4.6/§4.8 的符号；§4.2 ⑤ 指向 §4.3；§4.3A 的发布段在 §4.4–§4.8 展开。四处都已在文中括注目标节，且当前节的「学会什么」只要求知道名字与顺序、不要求细节，判不构成 H1，只记指路。
- 大纲读者问句: §3.1 无前置缺口；§3.2 无；§3.3 需要的 `BootStorage` 在 §3.2.1 已给；§3.4 需要的 D-I3 在 §3.2.1 已给；§3.5 无；§3.6 需要的 `FileLoader` 在 §3.5 已给；§3.7 需要的 authority 分类在 §3.3 已给；§3.8 需要的 D-I1–D-I4 与门链在 §3.2.1/§3.7 已给；§4.1 引用的 §4.6/§4.8 在后文（已指路）；§4.2 引用的 §4.3 紧随其后（已指路）；§4.3 无；§4.3A 引用的接收段在 §4.4–§4.8（已指路）；§4.4 引用的 §4.5 紧随其后（已指路）；§4.5 无；§4.6 回指 §3.4；§4.7 回指 §4.1；§4.8 无；§4.9 回指 §3.8/§4.7/§4.8。
- 大纲越界: 无（未引用 meta 中间产物；未把 02/03 机制写成 01 的内容；失败对照只在 §3.8，§4.3A 的验证覆盖已明确不是不变量对照）。
- 盲重建分歧: 无（重建节序与大纲一致）。
- 结构判定: 节序成立，未发现 H1/H2/H3 级问题；两条 P3 为锚点与序列完备性。

SUBAGENT WORK END
