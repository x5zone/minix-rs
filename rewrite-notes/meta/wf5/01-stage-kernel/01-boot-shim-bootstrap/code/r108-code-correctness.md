<!-- wf5 {"body_sha": "0034dfce5b2cd6fe37124a94b4259d0dba6f5efa016e43e92e769a1ec7a4a968", "commit": "1f5520d7e12fd4ea7d40d239b590b0f626857e4c", "dispatch": "ses_wf501bootcode108codec04cfd02b9ee5", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r108-1650184f/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r108-1650184f/inputs/body-ch12-7e755af2.md": 1.0}, "role": "code-correctness", "round": "r108", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch4. 衔接声明 — 该节称「直核辅助面的 DTB 几何/halt 臂与两处 bump 重叠 assert 作为不可稳定合成的测试范围登记在 01-test-scope.txt」，但 rewrite-notes/meta/design/01-stage-kernel/01-test-scope.txt 现在只有回归门 crate 清单（minix-boot、minix-types、…），没有这些条目，读者按图索骥会找不到登记。 — 最小修法：把该句指向实际登记位置，或把这些不可稳定合成项补登记进 01-test-scope.txt。 — 依据: §Ch4. 衔接声明
- [P3] §Ch3. 决策清单 — 该节称 SourceRecord.id 是 local_source 的同值别名，但 WireSourceRecord::decode 只在 DTB 分支校验 local == id；UEFI 分支只校验 local == a，一条 id=5、local=3、origin index=3 的 wire 会解出 id != local_source 的记录。 — 最小修法：UEFI 分支同样拒绝 local != id，并同步调整 every_source_kind_and_origin_round_trips 中 id 与 local 不一致的构造。 — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4, fact:fact#F5, body-ch12:§1.2
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — 依据: §Ch2. 四条不变量, fact:fact#F5, body-ch12:§2.0
- §Ch3. 决策清单 OK — 依据: §Ch3. 决策清单, body-ch12:§2.2, fact:fact#F1
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明, fact:fact#F4, body-ch12:§2.1

## Probes
- CE-01: PASS — evidence: 表：failures 为空，warnings 仅 CE-02/CE-05/CE-06/CE-08（不含 CE-01）
- 反例: Ch2.D-I4 + os/kernel/src/lib.rs:arch_boot_finish、os/kernel-image/src/bootface_common.rs:run_self_boot — 假定直核接收面漏掉来源审计：arch_boot_finish 只跑宽松的 validate_before_tables，但发送面 run_self_boot 在 arch_boot 前已跑严格的 validate_requiring_sources，kmain 入口还会再审计一次，因此构造不出「无来源记录进入建表」的可达反例；我核对的正是这三处调用顺序。
- 范围疑问: memmap_source.rs:collect_owned 的 /memory 重复判定用原始元组对页对齐后的 panorama 比较，未对齐的重复 /memory 元组会被判 OverlappingMemoryRanges 而不是去重；该符号不在本篇 code-scope，仅记录不判。

SUBAGENT WORK END
