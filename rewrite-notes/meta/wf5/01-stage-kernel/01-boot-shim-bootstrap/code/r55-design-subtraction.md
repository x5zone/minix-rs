<!-- wf5 {"body_sha": "35f76c7f2d8a6266114e2d7b97519d8b9ce533b4702375ae134c96a0e84ad0c5", "commit": "8eab741c90f1259a58cc85703ae0ae2d1a442366", "dispatch": "ses_wf501bootcode55designc7d1397374be", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r55-c8862fea/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r55-c8862fea/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r55", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — D-I4 的校验入口在代码里多出一层只为与 `validate_view` 对称的私有转发 `check_boot_postconditions_view`：它唯一的生产调用者是同名方法 `BootReport::check_boot_postconditions`，方法体只有一行转发。 — 最小修法：把断言体内联进该方法并删除该私有自由函数，三个生产调用点与断言集合都不变。 — 依据: §Ch2. 四条不变量
- [P3] §Ch3. 决策清单 — P-7 把 4 B `_padding` 的理由只写成「对齐填充」，但去掉该字段后 `#[repr(C)]` 的 i64 对齐仍把 sizeof 补到 32，真正承重的是 GET_KINFO 尾 4 个 C 可见字节的确定零值（C 的 `kinfo` 是静态存储，`do_getinfo.c` 整结构拷贝），按现措辞它容易被当成可删的冗余。 — 最小修法：把 P-7 的括注改为「显式化尾部对齐填充并保证零值」，`kinfo.rs` 的同段注释同步。 — 依据: §Ch3. 决策清单
- [P3] §Ch3. 决策清单 — P-8 的 [ARCH] 把十条可观察分歧全部外推给尚未撰写的正文 §3.2.2，而当前唯一清单（`boot_params.rs` 模块注释）把 C 基线写成「命令行可覆盖生成的 ARCH/BOARD（C lets it）」；两端口 C 都是先解析 cmdline、后写生成键，`mb_set_param` 先删同名键，生成值获胜，照此成文会把错的 C 基线写进正式稿。 — 最小修法：把该括注改为「C 接受命令行同名记录、随后由生成键删除或替换」，并把「BOARD 记录不生成」单列为一条分歧，设计 P-8 摘要同步。 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 fact:fact#F1, body-ch12:§1, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — 对照 fact:fact#F5, body-ch12:§2.2, §Ch3. 决策清单
- §Ch2. 四条不变量 OK — 对照 body-ch12:§2.0, fact:fact#F2, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — 对照 fact:fact#F4, body-ch12:§1.3, §Ch4. 衔接声明
- §Ch4. 衔接声明 OK — 对照 fact:fact#F3, body-ch12:§2.3, §Ch2. 四条不变量

## Probes
- CE-01: PASS — evidence: 表：failures=[]；warnings=CE-02/CE-05/CE-06/CE-08 均为 REPORT；freeze_failures=[]；代码集 9 个 os/**/*.rs 文件
- 删法: §Ch2/D-I4 + os/libs/minix-boot/src/kernel_info.rs:check_boot_postconditions_view — 删掉该私有转发，把断言体内联进 BootReport::check_boot_postconditions；三个生产调用点读同一方法，语义覆盖不减。
- 可删句: os/libs/minix-boot/src/boot_storage.rs 的 BootReport.source_records 第二段（“Provenance records for the two map tables…”）与首段重复，删后语义不减。
- 减法棘轮: 01-design.v4 没有 SUBTRACTION-TABLE；本轮按 Ch1 三类落点 + Ch3 八条决策手工清点新增抽象（约 21 项），未发现无落点的占位抽象。
- 教学概念账: 三份数据 + 一条衔接是必要概念；MapCounts 只为双表单次提交服务，读者不必当成新概念；其余 SourceRecord/BootReport 等均有 Ch1/Ch3 落点。
- 范围疑问: 01-code-scope.txt 仍列 ValidationLevel、as_report、vir_kern_start、freepde_start、getinfo_kinfo_payload、kernel_virt_base 六个已不存在符号；本轮按提示全量审对应文件，建议随设计冻结更新 scope。
- 回读: D-I4 的「validate_view 只按 RAM 权威分级」与 arch_boot_finish、v1 decode、kmain 三处调用序逐条对过，无矛盾。
- 结构判定: 三份数据 + 一条衔接的结构成立；五个位置没有可整块删除的抽象，剩余问题为记录级。

SUBAGENT WORK END
