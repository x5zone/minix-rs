<!-- wf5 {"body_sha": "7c2fb24f77bb7103063ef4adbe3bbedeb69fe85f53e448044c56da2a829c37c8", "commit": "80f69d0587f1bc851228278480b713dc86db8005", "dispatch": "ses_wf501bootcode17design6597539802ae", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r17-a537972b/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r17-a537972b/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r17", "rules": "923163dadd81fa89", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch3. 决策清单 — P-4 的落点 `memmap_source.rs` 同时定义 `PhysicalRange` 与字段完全相同的 `SourceRange`，前者只给 `push_source` 做一次字段转手，后者才是 `SourceRecord.range` 的唯一形态，属于可整块删除的重复类型（`SourceRange::physical` 的注释还指向不存在的方法）。 — 删 `PhysicalRange`，`push_source` 直接收 `SourceRange`，`projectable_end` 移到 `SourceRange`（或收成自由函数），删除 `SourceRange::physical` 的失效注释，并更新 `lib.rs` 重导出与 `handoff_v1.rs` 的注释引用；`SourceRecord.address_domain` 仍承担物理/虚拟区分，语义覆盖不减。 — 依据: §Ch3. 决策清单, §Ch2. 四条不变量
- [P3] §Ch3. 决策清单 — P-7 的落点 `kinfo.rs` 模块注释说 `vir_bytes` 字段 widen to `u64`，但 `KinfoStruct` 的 `user_sp`/`vir_kern_start` 实际是 `i64`，读者会误判符号性。 — 把注释改为 `i64`，或把字段统一改为 `u64` 并同步 `kinfo_payload`/RS 的读取。 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — 依据: §Ch2. 四条不变量, §Ch4. 衔接声明
- §Ch3. 决策清单 OPEN — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明, §Ch1. 核心抽象
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付"

## Probes
- CE-01: PASS — evidence: 表：failures 空（代码集 9 个 os/**/*.rs 文件）
- 删法: §Ch3 P-4 / os/libs/minix-boot/src/memmap_source.rs:struct PhysicalRange — 删除与 SourceRange 字段相同的转手类型，push_source 直接收 SourceRange，projectable_end 移到 SourceRange；AddressDomain 已承担物理/虚拟区分，语义覆盖不减。
- 回读: 对照了设计 Ch1–Ch4、fact#F1/F2/F5、body-ch12 §1–§2 与 9 个代码文件的当前落点；本轮认定的整块删除候选是 PhysicalRange，其余抽象或有两个以上实现，或是封非法态/所有权边界的类型，暂不作为整块删除候选。
- 可删句: memmap_source.rs 中 `SourceRange::physical` 的描述指向不存在的方法，随 PhysicalRange 合并一并删除。
- 结构判定: 五节设计无需合并；P-1–P-8 的落点与代码集一一可指认。
- ARCH对账: Ch1 内存表与 P-5/P-6/P-7/P-8 的 [ARCH] 在代码落点均有同口径标记，未发现只在代码标注的偏离。
- 未读懂处: 没有需要回读的段落。

SUBAGENT WORK END
