<!-- wf5 {"body_sha": "49732f00fb35d9794b683dd2013bc597b82615c5dfc987c2a89db6eefeea1747", "commit": "5a68439e2c47c7865eb164ae69d60043816c3ec7", "dispatch": "ses_wf501bootbodych312instru8ab2093361c7", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r12-4f20fb6b/artifact/body-ch34-9d7d33c6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r12-4f20fb6b/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r12", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §3.2 — 23 字段表前的括注同时交代行数、合并行、列语义与 GET_KINFO 存活，读者在见到表格前就要背四层口径。 — 括注只留计数，其余两层移到表后一句话。 — 依据: outline-ch34:§3.2
- [P3] §3.7 — 门表列六道门（含 `boot_validate_and_prepare`），而大纲 §3.7 写“门链共五道”，§4.4.1 也称“六道门”。 — 统一成“五道校验门 + 一道准备门”，或在表前说明第六道的来由。 — 依据: outline-ch34:§3.7
- [P3] §4.4 — 分层第 1 条把 `boot_validate_and_prepare` 标“建表前”，第 2 条把 `validate_before_tables` 标“建表前门”，§3.7 又用“建表前”指 `check_boot_postconditions`。 — 第 1 条改“建根前”或“准备段”，只留 `validate_before_tables` 用“建表前门”。 — 依据: outline-ch34:§4.4

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F4
- §3.2 OK — 对照 outline-ch34:§3.2、code:§Ch1. 核心抽象
- §3.3 OK — 对照 outline-ch34:§3.3、fact:fact#F5、code:§Ch2. 四条不变量
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch3. 决策清单
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch4. 衔接声明
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1
- §4.2 OK — 对照 outline-ch34:§4.2
- §4.3 OK — 对照 outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — 对照 outline-ch34:§4.4
- §4.5 OK — 对照 outline-ch34:§4.5
- §4.6 OK — 对照 outline-ch34:§4.6
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F2
- §4.8 OK — 对照 outline-ch34:§4.8
- §4.9 OK — 对照 outline-ch34:§4.9

## Probes
- 新概念清单: §3.1 交接边界（wire/BootReport、arena、三条 v1 路径、两个直核面）；§3.2 四类型与 D-I1–D-I4；§3.3 两张内存表、SourceRecord、RamAuthority、覆盖审计；§3.4 bump 换手与页目录槽位；§3.5 FileLoader/FileBytes 与 crate 依赖方向；§3.6 三条生产链 + 两条直核辅助面；§3.7 门链；§3.8 四类失败反例。
- 依赖图: §3.1 → §3.2（类型与不变量）→ §3.3（表与来源）→ §3.4（所有权/分配）→ §3.5–§3.6（取件与路径）→ §3.7（门）→ §3.8（反例）；Ch4 复用 §3 的名字，按 §4.1 → §4.2 → §4.3/§4.3A → §4.4 → §4.5 → §4.6 → §4.7 → §4.8 → §4.9 落代码。
- 引入顺序: 主体顺序与大纲一致；§3.2.1 的 SourceRecord、§3.2.3.1 的 bump 字段先于 §3.3/§3.4 出现，但都带回指或“运行期补”的限定，可接受。
- 章末掌握物: Ch3 小结回收 D-I1–D-I4 与四类反例；Ch4 小结回收“五路径发送 → 六落地区 → 两接收路径”，并交棒 Ch5/Ch6。
- 工作记忆: 跨节稳定编号只有 Step 0–4、UEFI 动作 1–9、防线 A–D（§4.1 明说），判定步 1–5 与十二条参数分歧限于节内，负荷被显式分层。
- 悬空概念: 未发现真正的悬空概念；bump、land_and_store、VmBootHandoff 等都在本章或后文给出定义或回指。
- 三架构段: §3.3 与 §3.6 逐字点明“实现各异、语义同一”；§3.4.3 以“三支走同一个 trait 方法”表达同一语义，未只堆三种机制；§4.1 寄存器表先声明“三条 v1 路径都只传 arena 基址一个数”。
- 结构判定: Ch3 有失败对照与小结；Ch4 无失败对照，§4.3A 的“失败覆盖”表是验证覆盖而非反例教学；两章都有小结，无问题入口/前置基础/最小复算/术语表构件。
- 节序建议: 维持现行 §3.1–§3.8、§4.1–§4.9 顺序；若再版，可在 Ch3 开头加一张“四个问题 → 章节”的路线图，降低长章的前向引用负荷。
- 未落地前置: 未发现；本章对 §1.2、Ch1 §1.3、02 篇 4.5 节、§5.3 的引用都带明确坐标。

SUBAGENT WORK END
