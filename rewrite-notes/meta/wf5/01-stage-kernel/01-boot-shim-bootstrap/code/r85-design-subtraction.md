<!-- wf5 {"body_sha": "0e26d33030c09b7c45df713084dc63ca259c777580f41699cfa65245fb72578c", "commit": "b4624b94a7bde71755370e17e969a5be4d1a40cd", "dispatch": "ses_wf501bootcode85design843b3b06a9c6", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r85-a96a1860/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r85-a96a1860/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r85", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — validate_view 把同一事实写了三遍：`authority: Option<RamAuthority>` 之外又派生 `let strict = authority.is_some()`，严格段再用 `authority.expect(...)` 拆包；同函数里的 `const MULTIBOOT_PARAM_BUF_SIZE: usize = 1024` 也与同 crate 的 `boot_params::PARAM_BUF_CAP`（同为 1024）重复。 — 删掉 `strict`（两处判空改用 `authority.is_some()`，第六段改为 `if let Some(authority) = authority`），并删掉本地常量改引 `crate::boot_params::PARAM_BUF_CAP`；三处取值相同、分支可达集不变。 — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- [P3] §Ch2. 四条不变量 — `WireSourceRecord::decode` 的 UEFI 分支在 `payload_ok` 已保证 `UefiDescriptor` 的 b/cut 为零、且随后 `matches!(origin, SourceOrigin::UefiDescriptor)` 会拒绝其他所有 origin 之后，仍检查 cut 与 b 是否为零，属于重复守卫。 — 该行删成 `if self.local != self.a { return None; }`，保留 origin 匹配；被拒集合不变（payload_ok 与 origin 匹配已覆盖这两种非法值） — 依据: §Ch2. 四条不变量, §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — 依据: §01-design.v4, fact:fact#F1, fact:fact#F2, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: §01-design.v4, §Ch2. 四条不变量, fact:fact#F5, body-ch12:§2.0, body-ch12:§2.1
- §Ch3. 决策清单 OK — 依据: §01-design.v4, fact:fact#F3, fact:fact#F4, body-ch12:§1.3
- §Ch4. 衔接声明 OK — 依据: §01-design.v4, fact:pre, body-ch12:§1.0

## Probes
- 删法: §Ch1.3 / os/libs/minix-boot/src/boot_storage.rs:BootReport+MapCounts / os/libs/minix-boot/src/memmap_source.rs:RamAuthority+AddressDomain::Virtual / os/boot-shim/src/loader.rs:FileBytes+FileLoader — 五个合并候选逐一核过：KernelInfo 并入 BootReport 会把 RAM 权威挪到发送边界，拒绝；FileLoader 有两个真实实现（UEFI、U-Boot）与多处调用，不可内联；RamAuthority、AddressDomain::Virtual、FileBytes→Cow 三项已有作者豁免记录，不重报；判定范围内没有可整块删除且语义覆盖不减的层。
- 减法棘轮: 本轮没有 SUBTRACTION-TABLE（设计 v4 无此节，dispatch 也未给），无法做行数等式；代码集里的 trait/newtype/间接层已在上面逐项清点，未发现无主的占位抽象。
- 结构判定: 设计五个位置与代码集对得上；Ch1/Ch2 的接收侧主张与 minix3 main.c/pre_init.c 一致；Ch3 的 P-1..P-8 与 P-6-A/P-6-B 各有落点符号；Ch4 的 halt 臂枚举与 run_self_boot 的 11 个 halt 调用点（10 类消息）相容。
- CE-01: PASS — evidence: 表：failures 为空
- CE-02: REPORT — evidence: 表：warnings 含 CE-02；判定范围内无 errno 映射代码
- CE-03: PASS — evidence: 表：failures 为空
- CE-04: PASS — evidence: 表：failures 为空
- CE-05: REPORT — evidence: 表：warnings 含 CE-05；设计 P-1..P-8 带三档与理由
- CE-06: REPORT — evidence: 表：warnings 含 CE-06；减法逐项核过，无阻断项
- CE-07: PASS — evidence: 表：failures 为空
- CE-08: REPORT — evidence: 表：CE-08=REPORT；判定范围内测试均有真实断言

SUBAGENT WORK END
