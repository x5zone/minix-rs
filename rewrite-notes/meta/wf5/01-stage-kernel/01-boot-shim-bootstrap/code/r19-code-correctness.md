<!-- wf5 {"body_sha": "f5a03489827ac600481f7dfebb42ddce4712833d235999a99808878ed1ff8da7", "commit": "c9ff935daf7be0bca8e3e48758158b359d8b7c1f", "dispatch": "ses_wf501bootcode19codec416d65a4d01b", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r19-e1703bf9/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r19-e1703bf9/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r19", "rules": "923163dadd81fa89", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P0] §Ch2. 四条不变量 — D-I2 的「reserved 投影按页向外取整」在 FirmwarePrefix 上没有兑现：`collect_arrays` 复用 `push_span`（先升起点、后降终点）投影前缀，合法 DTB `/memory` base=0x8000_0001、`firmware_reserve_end`=0x8020_0000 时 reserved 只有 [0x8000_1000,0x8020_0000)，[0x8000_0001,0x8000_1000) 既不在 free 也不在 reserved，映射丢失，而审计因把记录向外取整也发现不了。 — 前缀改用向外页取整（与 `declared_page_range` 同规则）并对 `/memory` 末尾夹取；补一个未对齐 base + 非零 fw_end 的用例。 — 依据: §Ch2. 四条不变量
- [P2] §Ch3. 决策清单 — 落点代码的测试注释仍直接使用设计台账编号（`handoff_v1.rs` 的 `D-I1` 两处、`kernel_info.rs` 的 `D-I4` 两处），违反 Ch3 末段“无台账编号”的注释纪律，读者没有这张表。 — 把 `D-I1:`/`D-I4:` 前缀换成结论句（如“wire types are fixed-width…”“BeforeTables checks layout…”），断言语义不变。 — 依据: §Ch3. 决策清单
- [P2] §Ch3. 决策清单 — P-8 的 `a_board_record_that_does_not_fit_keeps_the_arch_prefix` 场景里 BOARD 追加失败直接返回，`ParamStats.dropped` 仍为 0，而 `dropped` 的文档承诺是“因容量不足被整条丢弃的第一条记录及其后全部”，`run_self_boot` 打印 dropped=0 会误报无丢弃。 — 返回前把该 BOARD 记录计入 `stats.dropped`（至少 +1；若保留早退，文档写明输入尾部未扫描），并在该用例断言 `dropped == 1`。 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch3. 决策清单 RESOLVED — F-934eaceaa410 — "Rust 统一分词、拒绝与整条丢弃规则"
- §Ch2. 四条不变量 RESOLVED — F-a1d75400c892 — "（reserved 投影按页向外取整，审计对保留类记录做同样的取整再逐段链接）"
- §Ch3. 决策清单 RESOLVED — F-ef0ac6e61a62 — "`os/libs/minix-boot/src/boot_params.rs:fn normalize_param_buf`"
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单

## Probes
CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs，failures: []，freeze_failures: []
反例: os/libs/minix-boot/src/memmap_source.rs:push_span — `/memory` base=0x8000_0001、fw_end=0x8020_0000 时 FirmwarePrefix 被向内取整，[0x8000_0001,0x8000_1000) 从 free 与 reserved 两张表消失。
未读懂处: 正文 §3.2.2 不在本轮输入（body-ch12 只到 Ch2），P-8 的“十条可观察分歧”无法逐条对账。

SUBAGENT WORK END
