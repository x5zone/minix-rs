<!-- wf5 {"body_sha": "9bcd440f9eb7d524fcf58507132c678c4a09c5f97727e7522220b32a4a31de60", "commit": "d2f868ce6c2dcf7a2abee0281f0c0192e6ced4de", "dispatch": "ses_wf501bootcode65design0bf0829e7dad", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r65-fd48ea31/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r65-fd48ea31/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r65", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
删法: os/libs/minix-boot/src/memmap_source.rs:SourceRange::len — 全仓 os/ 只有 `source_range_keeps_domain_and_numeric_extent` 里的 `top.len()` 一处调用，生产路径无读者；删除该方法，测试改为 `top.end_exclusive - top.start as u128` 直接断言，语义覆盖不减。
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F5
- §Ch1. 核心抽象 OK — fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — fact:fact#F3, body-ch12:§1.3
- §Ch4. 衔接声明 OK — body-ch12:§1.0, fact:fact#F5

## Probes
删法: os/libs/minix-boot/src/memmap_source.rs:SourceRange::len — 生产路径零调用点；删后测试改算 end_exclusive - start，语义覆盖不减。
可删句: SourceRange::len（memmap_source.rs:473）只有测试读者；删法与替代断言见 Findings 的 删法 行。
回读: Ch2 D-I2 的页对齐 [ARCH] 与 minix3/minix/kernel/arch/i386/pg_utils.c:add_memmap 的 roundup(addr)/rounddown(len) 逐字对照一致；Ch1 的 4 GiB LIMIT 在 i386/earm 两份 pg_utils.c 均成立。
结构判定: BootStorage/BootReport/KernelInfo/BootHandoffV1 四层分别承担所有权、借用视图、接收静态视图、wire 布局，逐层删任一层都会让另一侧重建数组或把权威降为第二实参，未找到语义覆盖不减的整块删法。
教学概念账: 设计新增“来源记录/权威域/取件面”三个概念，前两个受 D-I2/P-2 契约约束且各有唯一读者，第三个是 P-6 对五条取件路径的汇总，未见可用既有概念无代价替换的新词。
族级终态: 已用 rg 扫过 9 个文件的 `impl.*Deref` 与 `fn [a-z_]+\(&self\)`：无 Deref/DerefMut、无 as_report/单行转发族；ValidatedKernelImage::layout 是判定范围外的单行转发，未判。
删除判据: 对 9 个文件逐符号在全仓 os/ 统计调用点；FileBytes::into_owned 在 uefi_helpers.rs 有生产读者，未判删；SourceRange::len 仅测试读者。
范围疑问: MapCounts 不在判定范围清单内（只有其宿主 fill_map_tables 在），其命名防交换的收益未作 finding，不影响 P-3 双表一次提交的契约。
CE-01: PASS — evidence: 表：CE-01 PASS（failures: []；freeze_failures: []）
未读懂处: 无（必读清单 20 项全部读完；D-I4 的三处校验时序在 kernel/src/lib.rs 的 arch_boot_finish、resume_v1_decode、kmain 逐一核对）
回执: 必读清单 20 项读毕（misc.rs 5115 行、memmap_source.rs 4167 行均分段读全）。

SUBAGENT WORK END
