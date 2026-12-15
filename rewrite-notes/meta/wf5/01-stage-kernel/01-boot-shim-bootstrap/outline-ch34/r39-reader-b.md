<!-- wf5 {"body_sha": "26633bbad4cee5a412134810fd5736d358c00a12db3927987cb8a849fda35ab9", "commit": "9718f5575eae03ec596b91b895e1900660d50997", "dispatch": "ses_wf501bootoutline39readere10573f791ef", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r39-3aaf9926/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r39", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §构件声明 — Ch4 术语候选把「落地区」定义为「`land_and_store` 深拷贝进的六个 `.bss` store」，但 §4.4 明确直核通路才是首次深拷贝、跨镜像通路只发布已校验快照，跨镜像侧六个 store 是解码阶段写入的，术语定义与本章落盘模型不符。 — 改为「落地区：接收侧最终快照背衬的六个 `.bss` store（直核首次深拷贝，跨镜像在解码时落盘）」。 — 依据: §构件声明, §4.4, §4.5
- [P3] §3.2 — 讲什么说「见 `BootReport` 定义」、学会什么要求说明 `BootReport` 与 `KernelInfo` 为何不合并，但本节代码锚点没有 `BootReport`，读者无法按锚点核实这条断言。 — 把 `os/libs/minix-boot/src/boot_storage.rs:BootReport` 加进 §3.2 的代码锚点。 — 依据: §3.2, code:§Ch1. 核心抽象
- [P3] §3.2 — 规约规则写「拒绝…内部键」，但全篇没有说明内部键指哪些键，十条可观察分歧里也没有对应条目。 — 给内部键一句定义或一个例子，或删掉这一项。 — 依据: §3.2, code:§Ch3. 决策清单
- [P3] §3.3 — `SourceRecord` 的字段括注只列「输入对象、种类、地址域、偏移、长度」，紧接着又用 `id`/`local_source` 讲别名与身份；`UefiExcluded` 只在句中一带而过，既无定义也无锚点，读者拼不齐记录模型。 — 括注补上 `local_source`（说明 `id` 是 wire 布局别名），并给 `UefiExcluded` 一句定义或一个锚点。 — 依据: §3.3, code:§Ch3. 决策清单
- [P3] §4.3 — 「（CE-08）」在全篇没有定义，读者不知道它是设计决策、检查项还是测试名。 — 写成「设计决策 CE-08（P-9 裁剪由带 `#[test]` 的集成测试钉住）」或删掉括注。 — 依据: §4.3, code:§Ch3. 决策清单
- [P3] §构件声明 — Ch4 小结的理由说「五条发送侧各有自己的取件、交接与异常出口」，但本章明确两条 UEFI 链共用入口与链、两条直核辅助面共享 `run_self_boot`，与本章不符。 — 改为「五条发送侧按三组各有取件、交接与异常出口」，保留后面的分组列表。 — 依据: §构件声明, §3.6, §Ch4 大纲（实现）
- [P3] §Ch3 大纲（设计决策） — 落点行承诺 P-1 见 §3.2/§3.4、P-3/P-4 见 §3.3、P-6 见 §3.6、P-8 见 §3.2.2，但这些 id 在对应节从未点名（P-8 只出现在 §3.2.1 教学要点），读者按 id 核对覆盖时会落空。 — 在各落点节首次出现处点名 id，或把该行改称「内容落点」并只保留真正点名的 id。 — 依据: §Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- [P3] §4.1 — U-Boot 准备段的句子以 `uboot_main` 为主语，却把 `install_dtb_ptr`/`install_boot_file_table`（本节锚在 `opensbi_helpers.rs:prepare_boot`）与 `parse_hex_arg`/`build_shim_table`（锚在 `uboot_main.rs`）串成一个序列，而 Ch4 章首表写入口是 `uboot_main` → `prepare_boot`，读者分不清各步属于哪个函数。 — 把主语改为 `prepare_boot`（由 `uboot_main` 调用），或逐步标出所属函数。 — 依据: §4.1, §Ch4 大纲（实现）

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 对照 §本质 / 大纲原则、§构件声明、§审查
- §本质 / 大纲原则 OK — 对照 code:§Ch1. 核心抽象、code:§Ch2. 四条不变量
- §构件声明 OPEN — 依据: §构件声明, §4.4, §4.5
- §Ch3 大纲（设计决策） OK — 对照 code:§Ch3. 决策清单、§3.2、§3.3、§3.6
- §3.1 OK — 对照 code:§Ch1. 核心抽象、fact:fact#F4、§3.6
- §3.2 OK — 对照 code:§Ch1. 核心抽象、code:§Ch2. 四条不变量、code:§Ch3. 决策清单
- §3.3 OK — 对照 code:§Ch1. 核心抽象、code:§Ch2. 四条不变量、code:§Ch3. 决策清单、fact:fact#F5
- §3.4 OK — 对照 code:§Ch2. 四条不变量、§3.2
- §3.5 OK — 对照 code:§Ch3. 决策清单
- §3.6 OK — 对照 code:§Ch3. 决策清单、code:§Ch4. 衔接声明、§3.3
- §3.7 OK — 对照 code:§Ch2. 四条不变量、§3.2、§3.3
- §3.8 OK — 对照 code:§Ch2. 四条不变量、§3.2、§3.7
- §Ch4 大纲（实现） OK — 对照 §构件声明、§3.6、code:§Ch4. 衔接声明
- §4.1 OK — 对照 §3.1、§3.5、§3.6、code:§Ch4. 衔接声明
- §4.2 OK — 对照 §3.2、§3.3、§3.7、code:§Ch4. 衔接声明
- §4.3 OK — 对照 §3.5、code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 code:§Ch4. 衔接声明、§3.8
- §4.4 OK — 对照 code:§Ch1. 核心抽象、§4.1
- §4.5 OK — 对照 code:§Ch1. 核心抽象、§3.3、§4.4
- §4.6 OK — 对照 §3.4、§3.7、§4.1
- §4.7 OK — 对照 fact:fact#F1、fact:fact#F2、fact:fact#F3、code:§Ch4. 衔接声明
- §4.8 OK — 对照 code:§Ch4. 衔接声明
- §4.9 OK — 对照 §4.7、§3.8、code:§Ch4. 衔接声明
- §审查 OK — 对照 §构件声明、§3.3、§3.6

## Probes
- 盲重建: Ch3 重建为 协议边界 → 类型与字段台账 → 参数表 → 内存表与来源 → bump 换手 → 取件抽象 → 路径分组 → 门链 → 失败对照；Ch4 重建为 入口链 → UEFI 九动作 → 取件与裁剪 → 直核准备与验证覆盖 → 接收构造 → 落地区 → arena 换手 → C 对照 → DM 入口 → 边界归属。与实际节序一致。
- 依赖边: §3.2 → §3.7（D-I1–D-I4 先定名，门链后引用）；§3.6 → §4.1（3+2 分组先于逐路径实现）。
- 盲重建分歧: 无（Ch3、Ch4 重建节序与实际一致，没有依赖被放到使用之后）。
- 回读-Ch3: §3.1 问「五条路径是哪五条」→ §3.6；§3.2 问「成对校验、authority 从哪来」→ §3.7/§3.3；§3.3 问五条路径 → §3.6；§3.4 问门序 → §3.7；§3.7 的失败形态 → §3.8；其余节无未给的先行概念。
- 回读-Ch4: §4.1 问「换手、store_kernel_info、DM 细节」→ §4.6/§4.4/§4.8；§4.2 问失败对照与门序 → §3.8/§3.7；§4.3A 问接收侧与 DM → §4.4/§4.8；§4.8 的归章判断 → §4.9；均为显式前指，不构成依赖。
- 越界: 未发现；§4.8 只给 DM 概念入口并写明映射建立、粒度与页表内容归 02，与 design Ch4 的 01/02 分界一致。
- 结构判定: 节序合同成立，无 H1–H3；一条 P2 在 §构件声明（术语定义与 §4.4 不符），其余为记录级。

SUBAGENT WORK END
