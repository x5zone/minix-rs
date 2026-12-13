<!-- wf5 {"body_sha": "515a0fea4a7ebf9c5fbc672905a150cb22cb530866fe471970d6180452daac2b", "commit": "72975a2466768ea05d6999941dfcda69bbd4d090", "dispatch": "ses_wf501bootoutline12editor0a93ad9fdbde", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r12-903012c3/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r12", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P2] §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 — 本节把「每条失败臂由 QEMU、宿主谓词还是代码审阅兜底」写进「学会什么」与「教学要点」，这是验证覆盖的归属而不是实现结构，超出构件声明给 Ch4 的角色（每条启动路径在哪里发送、数据落在哪个 `.bss`、接收侧在哪里重建），与 §4.9「失败形态回指 §3.8」及构件声明「Ch4 失败对照：无」的边界相抵，且本节锚点只有 `run_self_boot` / `dtb_magic_ok` / `select_boot_table` / `arch_boot`，读者无从核对三条 QEMU 负例与「只靠代码审阅」的两条重叠臂 — 保留「几何 → 摆件 → 填表 → 发布」序列与对 §4.6 的回指，把失败覆盖压成一句边界说明（回指设计 Ch4 的衔接声明与 §3.8 的四类反例），「学会什么」收窄为复述发送侧序列；若要保留覆盖归属，另补 QEMU 脚本与宿主夹具的可核对落点 — 依据: §构件声明, §4.9, §审查
- [P2] §4.1 入口与调用链 — U-Boot shim 的准备段只压成 `prepare_boot` 的一个括注，`parse_hex_arg` / `build_shim_table` / `install_dtb_ptr` / `install_boot_file_table` 只在章首表出现，没有任何一节承接，于是五条发送侧里只有 UEFI（§4.2）与直核（§4.3A）有落实的准备段，shim 自建 MNXBOOT1 表这个取舍（U-Boot 只 stage 文件、预置表的 `phys_addr` 可能读到陈旧值）在 Ch3/Ch4 都没有教学落点 — 在 §4.1 的 U-Boot shim 段补五个字段（或作 §4.3 之后一小节）：argv 解析、shim 自建表、`install_dtb_ptr`/`install_boot_file_table`，以及表项路径与槽位越界的 fail-closed，并补对应锚点 — 依据: §构件声明, code:§Ch4. 衔接声明
- [P3] §Ch4 大纲（实现） — 章首导览句「细节分别落到 §4.1–§4.3、§4.6」没有提新设的 §4.3A，而 §4.3A 正是两条直核发送侧的准备段；章首表自称「实际序列」，也在 UEFI 行漏了 §4.2 的 ② `reserve_kernel_span` / `record_kernel_span` — 导览改成「§4.1–§4.3A、§4.6」，表在 `load_kernel_with_loader_gated` 之后补 `reserve_kernel_span` / `record_kernel_span`，或在表下注明只列主干、诊断步骤（`report_memmap_source`）见 §4.2 — 依据: §4.3A, §4.2

## Verdicts

- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 依据: code:§Ch1. 核心抽象, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明, fact:fact#F1, fact:fact#F3
- §本质 / 大纲原则 OK — 依据: code:§Ch1. 核心抽象, code:§Ch2. 四条不变量, fact:fact#F1
- §构件声明 OK — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §Ch3 大纲（设计决策） OK — 依据: code:§Ch3. 决策清单
- §3.1 OK — 依据: code:§Ch4. 衔接声明, fact:fact#F4
- §3.2 OK — 依据: code:§Ch1. 核心抽象, code:§Ch3. 决策清单
- §3.3 OK — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单, fact:fact#F5
- §3.4 OK — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §3.5 OK — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §3.6 OK — 依据: code:§Ch3. 决策清单, fact:fact#F3, fact:fact#F4
- §3.7 OK — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §3.8 OK — 依据: code:§Ch2. 四条不变量
- §4.1 OPEN — 依据: §构件声明, code:§Ch4. 衔接声明
- §4.2 OK — 依据: code:§Ch4. 衔接声明
- §4.3 OK — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OPEN — 依据: §构件声明, §4.9, §审查
- §4.4 OK — 依据: code:§Ch1. 核心抽象, code:§Ch4. 衔接声明
- §4.5 OK — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §4.8 OK — 依据: code:§Ch4. 衔接声明
- §4.9 OK — 依据: code:§Ch4. 衔接声明
- §审查 OK — 依据: §构件声明, §3.3, §3.6, §3.8
- §4.6 RESOLVED — F-1677a57a21f2 — "直核辅助面的 DTB 几何与失败覆盖见 §4.3A"
- §Ch4 大纲（实现） RESOLVED — F-6ff121750c75 — "`alloc_root_page` / `alloc_bump_region` / `init_boot_pt_alloc` → ELF 段拷贝 → `load_boot_modules_into`"
- §4.7 RESOLVED — F-de69fc747311 — "语义对照分两组：接收侧 I1–I4 均有 C 对应"

## Probes

- 结构冗余: §4.1 的直核锚点括注与 §4.3A 都提到 `arch_boot` 发布，正文应只在 §4.3A 展开序列、§4.1 留链路。
- 节序风险: §4.3A 夹在取件函数节与接收构造节之间，依赖靠两节教学要点的回指收口，读序尚可。
- 三架构: Ch4 章首表以「同上 / 共用入口与链 / 公共尾同为 `arch_boot_finish`」点明实现差异与语义同一。
- 术语: 「落地区」在构件声明给出定义与理由，六个 store 清单里的用法一致。
- 参考手册风险: §4.5 六 store 表带写入者/容量/为什么落地，未退化成条目罗列。
- 回读: §4.1 判链路归属、§4.4 讲构造与 backing，两节读下来分工清楚。
- 最强结构风险: §4.3A 的失败覆盖半段（已写 [P2]），它把测试取证写成了 Ch4 的学会什么。
- 可删句: 无；§4.6 尾句对 §4.3A 的回指是必要衔接。

SUBAGENT WORK END
