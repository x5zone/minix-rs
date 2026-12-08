<!-- wf5 {"body_sha": "3432ac33a97239d1365ea961577fee18b19062782f464472ce9f3d349e5c36b7", "commit": "ce63ddf7b86aae3ecc7788095f4806caee160f2d", "dispatch": "ses_wf501bootcode20codec441efde9921c", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r20-eb64b4ba/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r20-eb64b4ba/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r20", "rules": "923163dadd81fa89", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch1. 核心抽象 — `os/libs/minix-boot/src/kernel_info.rs` 的 `reserved_regions` 注释把 firmware prefix 写成 `[DRAM_BASE, KERN_PHYS_BASE)` 全段被 carve out，但 `DtbMemoryMap` 的前缀经 `push_span` 内向取整，合法未对齐的 `/memory` base 会让首个不完整页的低地址部分既不在 memmap 也不在 reserved。 — 把注释改成“前缀按 `push_span` 向内取整后的范围”，或说明首个不完整页不投影。 — 依据: §Ch1. 核心抽象
- [P3] §Ch3. 决策清单 — P-2 的“没有 `From<InputObjectId>` 也没有 `from_tag`”缺主语；`InputObjectId::from_tag` 在 `handoff_v1.rs` 中确实存在并被 wire 解码使用，读者会把这条读成设计自相矛盾。 — 补主语为 `RamAuthority`：写成“`RamAuthority` 没有 `From<InputObjectId>` 也没有 `from_tag`”。 — 依据: §Ch3. 决策清单
- [P3] §Ch3. 决策清单 — P-7 的字段清单在括号里连写两遍（`（user_sp、nr_procs、nr_tasks、release、version）（user_sp/nr_procs/nr_tasks/release/version）`），读者会以为两组字段有区别。 — 删掉第二组括号。 — 依据: §Ch3. 决策清单
- [P3] §Ch3. 决策清单 — `handoff_v1.rs` 的 `ARENA_CAP` 注释说当前布局“uses seven of the eight pages”，但 `WIRE_SOURCES_END = 29184 = 7×4096 + 512`，实际占满七页并占用第八页前 512 字节。 — 改成“seven full pages plus 512 bytes of the eighth”，或直接写 29184/32768。 — 依据: §Ch3. 决策清单
- [P3] §Ch3. 决策清单 — `ParamStats.dropped` 的注释承诺“第一条放不下及其后全部”，但生成的 `BOARD` 记录放不下时 `normalize_param_buf` 只 +1 就早退，输入尾部没有扫描，`dropped` 会少于实际丢弃数。 — 在注释写明该早退分支不扫描输入尾部，或改为继续扫描并按输入记录累加 `dropped`。 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 RESOLVED — F-e9c3b8eda03e — "固件前缀由 `/memory` 经 `push_span` 内向取整，与 C 的 `add_memmap` 的 roundup/rounddown 一致"
- §Ch3. 决策清单 RESOLVED — F-69f97528d3fe — "落点代码的注释遵守 `prompt/review-rules/code-review.md` 的注释纪律"
- §Ch3. 决策清单 RESOLVED — F-a552b65ca37e — "Rust 统一分词、拒绝与整条丢弃规则，UEFI 与 DTB 两源共用"
- §Ch4. 衔接声明 OK — 依据: §Ch2. 四条不变量, body-ch12:§2.0, body-ch12:§2.1

## Probes
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件，failures=[]，freeze_failures=[]
- 反例: §Ch3.P-6 — `run_self_boot` 在 `dtb_bounded` 之前从 `params.dtb_pa` 读 40 B DTB 头；固件 a1 若指向 DRAM 末端或未映射页，读会先 fault，预期的“DTB blob escapes DRAM bound”halt 分支不会执行；按固件 DTB 指针可读的信任前提记录，不升级为 finding。
- 回读: §Ch2.D-I2 — F-e9c3 的 `[0x8000_0001, 0x8000_1000)` 缺口现在由 inward 取整的契约覆盖；`records_cover_mixed` 对 `FirmwarePrefix` 用 raw extent，代码与设计文本一致。
- 结构判定: §Ch1 与 §Ch3 的落点符号 `KernelInfo`、`BootReport`、`BootHandoffV1`、`BootStorage`、`FileLoader`、`run_self_boot`、`KinfoStruct`、`normalize_param_buf` 逐一在 code 中存在，未发现新的 P0/P1/P2。
- 可删句: §Ch3.P-7 的第二组字段括号（已作为 P3 报出）。

SUBAGENT WORK END
