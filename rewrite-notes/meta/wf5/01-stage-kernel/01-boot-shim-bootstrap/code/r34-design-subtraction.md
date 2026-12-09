<!-- wf5 {"body_sha": "83ea7ae50049296aedfffd7abab94441e52672a6ba4b818a7fec2c8db7071cc3", "commit": "2ba0d80e4b577c95052bfcee232768e739910691", "dispatch": "ses_wf501bootcode34design2b87ede3b1a0", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r34-c980b596/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r34-c980b596/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r34", "rules": "b384e408983c9ffe", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS"
- §Ch3. 决策清单 RESOLVED — F-9997760653ae — "`os/kernel/src/misc.rs` 的 `getinfo_kinfo`"
- §Ch2. 四条不变量 RESOLVED — F-b4cbd7628fe2 — "只按「是否声明了 RAM 权威」区分宽松/严格两级"
- §Ch3. 决策清单 RESOLVED — F-eb086d66d562 — "`load_segments_into_buffer` 只在测试里编译"

## Probes
- CE-01: PASS — evidence: 表：failures = []（代码集 9 个 os/**/*.rs 文件，机械层无失败项）
- 删法: §Ch2/§Ch3/§Ch4 与 os/libs/minix-boot/src/{kernel_info,boot_storage,handoff_v1}.rs — 逐项试删：KernelInfo 外层并入 (BootReport, RamAuthority) 会改 30+ 处 Deref 读点并让发送边界出现第二份权威；MapCounts 退回 (usize, usize) 只省 6 行却丢掉字段名防换位；envelope_offsets 被 handoff_v1_read/write 与 ebs_map 测试实际引用。语义覆盖均不减，判保留。
- 范围文件: 01-code-scope.txt 仍列 ValidationLevel、getinfo_kinfo_payload、kernel_virt_base 三个已删除符号；按提示已全量读取相关文件，未据此写 finding。
- 减法棘轮: 判定范围内没有未记账的新增 trait/newtype/间接层；P-2、P-6-A、P-6-B 三项「保留」均已有作者裁决或豁免记录，不重报。

SUBAGENT WORK END
