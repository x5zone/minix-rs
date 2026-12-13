<!-- wf5 {"body_sha": "e30fdf985a02219318f08ef2abc5897385c75cece9c9c971104dd119713d0d9c", "commit": "1f83a9bc5cbaf0c4a4da7e28e36c49606837edf1", "dispatch": "ses_wf501bootoutline06instru12fa4203340d", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r06-50a8a810/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r06", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §3.3 — UEFI 分句只写“把内核预留成 `LOADER_DATA` 并落保留表”，漏了模块 blob 在 UEFI 腿同样是 `LOADER_DATA`（不在 memmap、落保留表）；读者会以为 UEFI 的模块留在可用表里，正文照写会把模块 blob 交给 VM — 在 UEFI 分句补“模块 blob 同样按 `LOADER_DATA` 落保留表、不在 memmap”，并在 §4.3 的 `load_boot_modules_into` 说明里点出 UEFI 的 `alloc_module_pages` 返回 `LOADER_DATA` — 依据: §3.3, code:§Ch1. 核心抽象
- [P3] §3.2 — P-9 句把“`module_list` 的 `len`”当成 C 字段；C 的 `multiboot_module_t` 用 `mod_start`/`mod_end`，没有 `len`，正文可能写成 C 有 `len` — 改成“每个模块记录的长度（Rust `BootModule.len`）裁到最后一个 PT_LOAD 文件末端”；C 侧用 `mod_start`/`mod_end` 报整段模块文件 — 依据: fact:fact#F1, code:§Ch3. 决策清单
- [P3] §Ch4 大纲（实现） — 开头说“`store_kernel_info` 是 `resume_additive` 的内部首步”，但 `resume_additive` 实际先跑 `boot_validate_and_prepare`、`plan_dm_policy`、`set_current_root_phys` 再 `store_kernel_info`；正文照写会与源码矛盾 — 把“内部首步”改为“在建立 Direct Map 前落盘” — 依据: §4.1, code:§Ch4. 衔接声明
- [P3] §4.6 — 学会什么要求“在代码里定位 init、resume 与 `BUMP_NEXT` 三处续接字段”，代码锚点只列 `resume_boot_pt_alloc` 与 `BUMP_NEXT`，init 只在上游 §3.4 出现 — 把 `os/kernel/src/boot_alloc.rs:init_boot_pt_alloc` 补进 §4.6 的代码锚点 — 依据: §4.6, §3.4

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 RESOLVED — F-ec4d4445e3de — "设计编号口径：D-I1–D-I4、P-1–P-9（含 P-6-A/P-6-B）"
- §本质 / 大纲原则 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §构件声明 RESOLVED — F-bb601eb45ced — "P-1–P-9（含 P-6-A/P-6-B，P-9 为模块长度裁剪）"
- §Ch3 大纲（设计决策） RESOLVED — F-00610c8b08ab — "本章决策覆盖 P-1–P-9（含 P-6-A/P-6-B）；P-9 的模块长度裁剪在 §3.2.1 台账与 §4.2 ⑤ 落地，代码锚为 `load_boot_modules_into`。"
- §3.1 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则, fact:fact#F1, fact:fact#F4
- §3.2 OPEN — F-e0e3c0547d0d — §3.8 的 D-I3 反例已标注 UEFI 例外，但类型分工段的 `BootStorage` 角色句（“`BootStorage` 是字段私有、每族 `fill_*` 只接受一次调用、`report()` 只暴露已提交前缀的所有者”）仍无该例外，读者在类型分工处仍会把 `BootStorage` 当成所有来源记录的所有者
- §3.3 OPEN — UEFI 模块 blob 的归属未写进按通路分句 — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §3.3, code:§Ch1. 核心抽象
- §3.4 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §3.3, code:§Ch2. 四条不变量
- §3.5 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §3.2, code:§Ch3. 决策清单
- §3.6 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §3.1, code:§Ch3. 决策清单
- §3.7 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §3.4, code:§Ch2. 四条不变量
- §3.8 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §3.7, code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §4.1, code:§Ch4. 衔接声明
- §4.1 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §3.1, §3.6, code:§Ch4. 衔接声明
- §4.2 RESOLVED — F-617cc9428e0f — "模块长度裁到最后一个 PT_LOAD 文件末端，C 报整段模块文件"
- §4.3 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §3.5, code:§Ch3. 决策清单
- §4.4 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §3.2, code:§Ch2. 四条不变量
- §4.5 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §4.4, code:§Ch4. 衔接声明
- §4.6 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §3.4, code:§Ch2. 四条不变量
- §4.7 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, fact:fact#F1, fact:fact#F2, fact:fact#F3, code:§Ch4. 衔接声明
- §4.8 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §4.1, code:§Ch4. 衔接声明
- §4.9 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §3.8, code:§Ch4. 衔接声明
- §审查 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则, §构件声明

## Probes
- 最强结构风险: §3.1 → §3.6 → §4.1 三处分别按“跨镜像/直核”“3+2”“三条生产链+两条直核面”分路径，读者可能以为有三套分类；§4.1 教学要点明说“分类只有一套”，§3.6 的 3+2 只是路径计数，故仍成立。
- 前置缺口: §3.2.1 — 台账要求读者区分 C `kinfo_t` 的 loader 载荷与内核自填字段（`boot_procs` 来自 `table.c:image`，`mbi` 是引导器信息），大纲只点名 `bootstrap_*` 退场，正文若只照 fact 的行而不在台账里给这两类例子，读者会把它们误当交接载荷。
- 回读: §3.7 的“成对门”与 §4.1 的“成对校验”、§4.2 ⑨ 的同名措辞指两对不同的门，回读时按括号里的函数名确认。
- 结构判定: §3.2（字段台账）→ §3.3（来源/内存表）→ §3.4（换手）与 §4.4（两条构造）→ §4.5（六个落地区）两条依赖边成立；未发现悬空概念。
- 三架构: §3.3 与 §3.6 都点明共同语义（§3.3“投影不同、语义同一”，§3.6“实现各异、语义同一”），不是只并列机制。

SUBAGENT WORK END
