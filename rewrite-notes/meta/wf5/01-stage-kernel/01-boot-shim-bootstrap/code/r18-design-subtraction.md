<!-- wf5 {"body_sha": "09a4068a8e6b644a6f7572b0abf9573cfc056d89da4a30346f7e1b18a4014183", "commit": "8ff3913aa4da52a1003e67fa2fc6de96b2e28f0d", "dispatch": "ses_wf501bootcode18design893feb48334f", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r18-977d40b2/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r18-977d40b2/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r18", "rules": "923163dadd81fa89", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-4 落点的 `SourceRange` 文档仍把 `SourceRange::physical` 称为唯一转换，而重复类型删除后 `SourceRange` 只剩 `new`/`len`/`projectable_end`，该引用指向不存在的方法 — 把这段改成「记录用 `AddressDomain` 说明范围的地址域；投影各自在构造物理页集前检查它，I/O 端口域不进入物理投影」，删掉 `SourceRange::physical` 的失效引用 — 依据: §Ch3. 决策清单
- [P3] §Ch2. 四条不变量 — D-I2 的「独立权威域，不从 wire tag 解码」易读成权威完全不出现在 wire 上；接收侧 `decode_envelope` 实际从信封 `ram_authority` 字段取 0/1、未知值拒绝，只有来源记录的 `input_object` tag 不能授予权威 — 改为「权威域独立：只从信封 `ram_authority` 的 0/1 取，未知值拒绝；来源记录的 `input_object` tag 不能充当权威」，与 P-2 的「无 `From<InputObjectId>`、无 `from_tag`」一致 — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- [P3] §Ch1. 核心抽象 — 「内核镜像在直核/自举与 U-Boot shim 通路留在表内」把「直核」与「自举」并列，读者会当成两条路径；这里指的就是 `run_self_boot` 的两条直核面，且同段「启动路径」与「通路」混用 — 改为「内核镜像在两条直核面（`run_self_boot`）与 U-Boot shim 通路留在表内」，后文统一用「通路」 — 依据: §Ch1. 核心抽象, §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — 依据: §Ch2. 四条不变量, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明, §Ch3. 决策清单
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS"
- §Ch3. 决策清单 RESOLVED — F-d9ed17c76862 — "`memmap_source.rs:struct SourceRecord`"

## Probes
- CE-01: PASS — evidence: 表：failures 为空、warnings 不含 CE-01
- 删法: §Ch3. 决策清单 / os/libs/minix-boot/src/memmap_source.rs:SourceRange — `SourceRange` 的文档段仍引用已删除的 `SourceRange::physical`；删掉该句、改写为「投影各自检查 AddressDomain」，注释语义不丢。
- 减法棘轮: 机制层 CE-06 为 warning 非 FAIL；本轮 diff 新增 trait/newtype/间接层 0，删除重复类型 1（`PhysicalRange`），无占位行。
- 结构判定: 五个位置都有代码落点可核（Ch1 三结构、Ch2 四条不变量、Ch3 P-1..P-8、Ch4 五条边界）；Ch4 的 `pair_and_classify`/`cross_validate_config_dtb`/`assert_bootstrap_outside_memmap`/`enter_kernel_image_v1` 调用点在 `uefi_helpers.rs`（`pair_and_classify` 定义在 `ebs_pair.rs`），`audit_source_coverage` 在 `opensbi_helpers.rs`。
- 教学概念账: 本轮未新增读者概念；`取件面`/`配对面` 是设计段里的生造复合词，正文首次出现时应写成「文件字节来源」/「分类侧」。
- 回读: `SourceRange` 的失效引用与 `decode_envelope` 的 `ram_authority` 解码是两处需要复核的残留。

SUBAGENT WORK END
