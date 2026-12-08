<!-- wf5 {"body_sha": "0062929eec6f25eedddad86c5ae4131e5f2fea7130cd94d02b54385467286b1a", "commit": "8ff3913aa4da52a1003e67fa2fc6de96b2e28f0d", "dispatch": "ses_wf501bootcode18codec23035b2225ae", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r18-977d40b2/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r18-977d40b2/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r18", "rules": "923163dadd81fa89", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P0] §Ch2. 四条不变量 — D-I2 的覆盖审计对合法的未页对齐 `/reserved-memory` 声明误报：`declared_page_range` 把预留投影向外扩到整页，而 `push_source` 只记录原始字节，`audit_source_coverage_for` 又按原始范围做 `records_cover`，触发条件是 `/reserved-memory` 子节点 `reg = <0x8000_4800 0x800>`（投影为 `[0x8000_4000,0x8000_5000)`，记录只有 `[0x8000_4800,0x8000_5000)`），后果是 `run_self_boot`/`opensbi_helpers` 的 `.expect("... no source record")` 在合法 DTB 上停机，且同文件测试 `dtb_source_records_cover_every_projected_span` 自己按 4 KiB 取整记录、生产审计没有取整，两处语义不一致 — 最小修法：在 reserved 覆盖审计中把 `FirmwarePrefix`/`ReservedOrdinary`/`ReservedReusable` 记录的范围按 4 KiB 向外取整后再交给 `records_cover`（保持 `/memory` 向内投影不变），并补一条未对齐预留的审计用例 — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- [P2] §Ch3. 决策清单 — P-8 的 `normalize_param_buf` 在 BOARD 记录因容量放不下时返回 `stats.bytes = 0`，但 ARCH 记录已经写进 `out`：x86_64 上 `out = [u8; 16]`、`board = Some("qemu")`、空输入时 ARCH 12 B 写入成功，BOARD 需 11 B 而失败，调用方 `fill_param` 按 0 提交就把已生成的 ARCH 丢掉，`ParamStats.bytes` 的“已写入字节数”承诺不成立 — 最小修法：BOARD 追加失败时在返回前令 `stats.bytes = len`（保留 ARCH），或清空 `out[..len]` 后返回 0（整体 fail-closed），并补一个 16 B 缓冲区用例 — 依据: §Ch3. 决策清单
- [P2] §Ch3. 决策清单 — P-8 落点的测试注释仍直接使用设计台账编号（`os/libs/minix-boot/src/boot_params.rs:rejects_malformed_board_values` 的 “P-8 generates the key only for a real value”），违反 Ch3 末段“无台账编号”的注释纪律，读者没有这张表 — 最小修法：把编号前缀换成结论句“the key is generated only for a real value”，断言语义保持不变 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象, fact:fact#F1, body-ch12:§1
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明, body-ch12:§1.0

## Probes
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件，failures/freeze_failures 为空
- CE-02/05/06/08: note — 机械表列为 warning，本角色只引用，不展开 CE 语义判定
- 反例: os/libs/minix-boot/src/memmap_source.rs:audit_source_coverage_for — 未页对齐的 /reserved-memory 声明（0x8000_4800+0x800）被投影为 [0x8000_4000,0x8000_5000)，原始记录只覆盖 [0x8000_4800,0x8000_5000)，审计返回 ReservedSpanWithoutSource，合法 DTB 在直核/U-Boot 发送面停机。
- 未读懂处: 无；必读的 9 个代码文件与 design Ch1–Ch4 锚点均已逐项对照。
- 可删句: 设计文本无重复句；代码注释中的 P-8 括注按注释纪律应删。
- 结构判定: Ch1/Ch2/Ch3/Ch4 与代码落点整体一致；发现集中在 Ch2 D-I2 的覆盖审计边界与 Ch3 P-8 的注释/容量边界。
- 回读: design Ch2 D-I4 与 kernel/src/lib.rs 的 arch_boot_finish、decode 后 store、kmain 三处校验时序对照完成。

SUBAGENT WORK END
