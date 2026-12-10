<!-- wf5 {"body_sha": "0eb070d8cf6a7f145360e19b4bab5d8fbeb7cfc028c64d3fc249dc66ea95c510", "commit": "fd628aea5aed3764e7a19eda5b66511fb81ae79c", "dispatch": "ses_wf501bootcode71design8efa5844f43f", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r71-d4d03e55/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r71-d4d03e55/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r71", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P3] §Ch3. 决策清单 — P-4 的 `SourceRecord` 落点里 `SourceRange::len` 全仓没有生产读者（只有 `physical_range_expresses_the_top_page` 一处测试断言），属于为对称保留的访问器 — 删掉 `SourceRange::len`，把该测试改为直接断言 `end_exclusive - start as u128`；记录层仍保留数值起止，语义覆盖不减 — 依据: §Ch3. 决策清单

## Verdicts

- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4, §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, fact:fact#F2, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — §Ch3. 决策清单, fact:fact#F3, fact:fact#F5, body-ch12:§1.3
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, fact:fact#F3, fact:fact#F4

## Probes

- CE-01: PASS — evidence: 表：failures 为空，代码集 9 个 os/**/*.rs 文件
- 删法: §Ch3 P-4 `SourceRange::len` — 全仓只有一处测试调用，删方法、测试改为直接算 `end_exclusive - start as u128`，语义覆盖不减
- 未读懂处: 无；五节设计与判定范围内的代码符号已逐一对照，范围外符号按清单排除
- 可删句: §Ch1 #3「发送侧借用视图」的括注可改成「借用视图（两侧共用同一形状）」，属措辞建议，未判 finding
- 回读: §Ch2 D-I4 的验证时序与 os/kernel/src/lib.rs 的 arch_boot_finish（validate_before_tables + check_boot_postconditions）及 resume 路径（validate_requiring_sources + check_boot_postconditions）逐条对上
- 结构判定: 五个位置都有真实代码落点；FileLoader 有 3 个实现，authority_has_source_record 有 2 处生产调用，没有可整块删除的 trait 或间接层
- [ARCH] 对账: Ch1 #1、D-I2、P-1/P-5/P-6/P-7/P-8 的标签与代码锚点一致；P-2/P-6-A/P-6-B 是作者豁免项，未重报
- SUBTRACTION-TABLE: 设计未附该表；CE 机械层把 CE-06 列为 REPORT 而非 FAIL，本轮不另判 FAIL
- 范围疑问: DtbMemoryMap/DtbMapOwned/collect_owned、KernelInfo::kern_stack_top、MapCounts 不在 `<NN>-code-scope.txt` 清单，未写 finding

SUBAGENT WORK END
