<!-- wf5 {"body_sha": "45d51d414119f86bd71e8000706ffcdaaf8a480a47240545461b1c1e0290c245", "commit": "90ea249d058be1e36bc3e430a8fe4cfa22474f43", "dispatch": "ses_wf502highecode67design1f5848e33b3a", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r67-70048c90/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r67-70048c90/inputs/body-ch12-6b123ce0.md": 1.0}, "role": "design-subtraction", "round": "r67", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch3. 决策清单 — M-3 落点 [test_segment_iter_truncated_mid_segment_is_err](os/libs/minix-elf/src/lib.rs) 等三条测试文档注释保留 old/previously 修复史（另一处在 test_segment_iter_filesz_exceeds_memsz_is_err，第三处在 test_segment_iter_reports_segment_data_out_of_bounds），违反 code-review.md 注释纪律 — 删去 old/previously 过程叙事，改写成现在时契约句「错误必须以 Err 上浮，不能把损坏镜像静默降级为少段镜像」 — 依据: §Ch3. 决策清单
- [P3] §Ch4. 衔接声明 — [module_source_overlaps_kernel](os/kernel-image/src/gates.rs) 只是 [span_overlaps](os/kernel-image/src/gates.rs) 的单行转发且只有 bootface_common.rs 一个生产调用点，删除后直调同一半开谓词语义覆盖不减 — 删该函数与其专用测试，调用点改写成 span_overlaps(entry.phys_addr, entry.len, pool.kern.start().0, pool.kern.end().0)，并同步删去 §Ch4 对该函数名的引用 — 依据: §Ch4. 衔接声明

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, fact:fact#F1, body-ch12:§1.1
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, fact:fact#F3, body-ch12:§1.2
- §Ch2. 四条不变量 OK — §Ch3. 决策清单, fact:fact#F1, fact:fact#F4, body-ch12:§2.1
- §Ch3. 决策清单 OK — fact:fact#F2, body-ch12:§2.5, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — §Ch3. 决策清单, fact:fact#F3, body-ch12:§2.2

## Probes
- 删法: 逐文件核过 12 个代码文件：trait 只有 HugePages（x86_64/aarch64/riscv64/SimPaging/Mock 多实现）与 HigherHalf（三架构加 Mock），无单实现单导入者 trait 可内联；可整块删的仅 module_source_overlaps_kernel 单行转发；BootWindows、BootAlloc、PlacementPool、SelfBootParams、ModuleCandidate/ModuleReject、PageSize 均有多个调用点或封住可命名非法态，删除会降低语义覆盖。
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs；failures 为空；freeze_failures 为空；warnings 为 CE-02/CE-05/CE-06/CE-08
- CE-03: PASS — evidence: 表：机械层 failures 为空（与 CE-01/CE-04 同一轮执行）
- CE-04: PASS — evidence: 表：机械层 failures 为空（与 CE-01/CE-03 同一轮执行）
- 减法账: 设计 .ld/决策表覆盖的抽象与正文一致；未发现为将来预留的扩展点或占位抽象；设计文档本身不含 SUBTRACTION-TABLE 节，该表属于 design-review 报告。
- 未读懂处: 无，全部必读材料已从头读完并对照代码锚点核对。

SUBAGENT WORK END
