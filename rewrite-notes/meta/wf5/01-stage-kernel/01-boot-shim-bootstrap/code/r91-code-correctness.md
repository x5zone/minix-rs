<!-- wf5 {"body_sha": "1371094613154a89fdd0d8036a6b00707b93d4b04647b36ff433bffa4f40ffdb", "commit": "e542def0a48f6007c08e2a811c049cb3dc1653a5", "dispatch": "ses_wf501bootcode91codeca410a987e8f5", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r91-d1229204/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r91-d1229204/inputs/body-ch12-ffb20015.md": 1.0}, "role": "code-correctness", "round": "r91", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-8 的理由句把 C 侧生成的参数键写作 `ARCH`，而 C 的 [ARCHVARNAME](minix3/minix/include/minix/const.h) 是 `arch`，[mb_set_param](minix3/minix/kernel/arch/i386/pre_init.c) 的删键比较用区分大小写的 `strncmp`：命令行给 `ARCH=foo` 时 C 不会删除或替换它，`param_buf` 会同时留下 `ARCH=foo` 与 `arch=i386`，Rust 生成大写 `ARCH` 并对两键做大小写不敏感拒绝，是比该句描述的 C 行为多出的一条可观察分歧。 — 把该句 C 侧的键名改为 `arch` 并注明 C 的删除区分大小写，同时把“大小写不敏感拒绝”补进 §3.2.2 的十条分歧（或把拒绝改成精确键名匹配）。 — 依据: §Ch3. 决策清单, fact:fact#F1, fact:fact#F2
反例: os/libs/minix-boot/src/handoff_v1.rs:WireSourceRecord::decode — 我尝试用“DTB input 带 UefiDescriptor origin”“UEFI input 的 local != a”“非物理域普通 kind”三类伪造绕过 canonical gate，分别被 origin/kind 检查、`local == a` 检查、非物理域检查拒绝，未找到可解码的非法记录。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, fact:fact#F3, body-ch12:§1.0
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch1. 核心抽象, fact:fact#F2, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — §Ch1. 核心抽象, body-ch12:§1.3, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F3

## Probes
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs 文件，failures 为空、freeze_failures 为空，warnings 仅 CE-02/CE-05/CE-06/CE-08
- 反例: kernel_info.rs:KernelInfo::validate_view — 我用“只有 1 条 authority 记录却要求覆盖两张表”“换一个 input_object 的记录凑覆盖”两类输入试 strict 分支，均在 `authority_has_source_record` 或 authority 过滤后的覆盖审计处失败；未找到“另一输入的记录冒充本面权威”的通过路径。
- 未读懂处: boot_params.rs:normalize_param_buf 的 `ParamStats.dropped` 在“容量门关闭后遇到畸形记录”时记 rejected 而非 dropped，与字段注释一致，但读者要读完循环体两处分支才能确认，建议在字段注释里点明这条优先级。
- 可删句: boot_storage.rs:BootReport 的 `reserved_regions` 文档以“Uses:”引出编号列表却只有 1 项，列表编号没有信息量，可改成一段普通说明。
- 回读: Ch2.D-I2 的“审计与投影同一取整”我回读了 `audit_source_coverage_for` 的 `records_cover_mixed`：非 `FirmwarePrefix` 记录向外取整、`FirmwarePrefix` 保持原始范围、随后贪心链接，与 `/memory` 的 `push_span` 内向取整和声明保留的 `declared_page_range` 外向取整方向一致。
- 结构判定: 设计把三份数据、四条不变量、决策清单与 01/02 边界分开，代码落点与 Ch3 的落点列逐项能对上；P-6 的“取件来源分叉、载荷形状同一”在 `FileLoader` 与 `run_self_boot` 两条路径上成立。
- 覆盖: 必读 20 个文件全部读完；代码侧重点核对了 `handoff_v1` 的布局门与 canonical 解码、`KernelInfo`/`BootReport` 的两级校验、`audit_source_coverage`/`audit_source_coverage_for` 的取整、`normalize_param_buf` 的容量/拒绝规则、`getinfo_kinfo` 的 32 B 载荷、`load_segments_*` 的跨度与越界门、`run_self_boot` 的四条几何臂与三条内容臂。

SUBAGENT WORK END
