<!-- wf5 {"body_sha": "1ee7b5c3af177bd6b310efa8a0c306be67c3033bc05938b53caf4749a89c7180", "commit": "355c1b57f4e95322226fb229344b4a432d838015", "dispatch": "ses_wf501bootcode08codec660a20ad7e51", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kerninfo.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r08-735e0f1a/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r08-735e0f1a/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r08", "rules": "0d3c4c20c1e11832", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）
反例: handoff_v1.rs:BootHandoffV1 — 若把 &[u8] 胖指针或 &'static 句柄写进 wire，size_of::<BootHandoffV1>()==128 的布局守卫与 di1 full-frame round-trip 测试立即失败，D-I1「值可跨镜像、指针/句柄不可」被类型与测试双重钉死。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch3. 决策清单, fact:fact#F1
- §Ch1. 核心抽象 OK — §Ch2. 四条不变量, fact:fact#F1, fact:fact#F5, body-ch12:§1.3
- §Ch2. 四条不变量 OK — §Ch1. 核心抽象, §Ch3. 决策清单, fact:fact#F2, fact:fact#F5
- §Ch3. 决策清单 OK — §Ch1. 核心抽象, §Ch4. 接缝声明, fact:fact#F4
- §Ch4. 接缝声明 OK — §Ch2. 四条不变量, fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§1.3

## Probes
CE-01: PASS — evidence: 表：failures=[]；freeze_failures=[]（warnings: CE-02/CE-05/CE-06/CE-08，无 CE-01 失败项）
回读: 重读 design Ch1–Ch4 五处位置与 10 个代码集落点，逐条对齐 P-1..P-8 与 D-I1..D-I4，未发现设计断言与代码或 C 锚点矛盾。
范围: 核对了 main.c:kmain 两次 memcpy 与 pre_init.c:get_parameters 的记账/裁表时序、handoff_v1 的 CAP 与布局/round-trip 守卫、kernel_info 的 validate_requiring_sources/validate_before_tables/check_boot_postconditions 入口、boot_storage 的 fill-once 与已提交前缀、memmap_source 的 coverage 审计及 FreeSpanWithoutMemorySource/ReservedSpanWithoutSource、boot_params 的统一分词与整条丢弃、kinfo/kerninfo 与 design 的 [ARCH] 三处一致。
未读懂处: Ch4 点名的 ebs_pair::pair_and_classify / enter_kernel_image_v1 / assert_bootstrap_outside_memmap / build_memmaps 不在本单元代码集，按「只看一手材料」未逐行对位，不作判定。
SUBAGENT WORK END
