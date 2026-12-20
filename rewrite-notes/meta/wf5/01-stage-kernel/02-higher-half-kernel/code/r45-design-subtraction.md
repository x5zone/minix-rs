<!-- wf5 {"body_sha": "e85e41378bd89cebadb363af3a6128c2c30f5aa890c2591d88ccc99e2297bb9d", "commit": "47582522dfa613973c92063c0267d0d0c2baebfc", "dispatch": "ses_wf502highecode45design64e82a0c72d3", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r45-aa166905/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r45-aa166905/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r45", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — `BootWindows` 的未初始化槽用合法的空区间 `EMPTY_PHYS_RANGE` 作哨兵、靠 `len` 截断，`as_slice` 才不暴露它；改成 `[Option<PhysRange>; MAX_BOOT_WINDOWS]` 后「未初始化」由 `None` 直接表达，`EMPTY_PHYS_RANGE` 常量与其不可达的 panic 臂一并消失，`check` 与 Step 1 循环改走 `iter().flatten()`，已映射窗口的集合不变 — 最小修法：改数组元素类型并机械替换上述读写点，测试改用 `iter().eq(...)` 或 collect 后逐项对照 — 依据: §Ch2. 四条不变量
- [P3] §Ch4. 衔接声明 — `name_slot` 的循环条件 `i < bytes.len() && i + 1 < NAME_SLOT` 在上一行 `assert!(bytes.len() < NAME_SLOT)` 成立后第二个合取项恒真（`i < bytes.len()` 蕴含 `i + 1 <= bytes.len() < NAME_SLOT`），删掉它后通过断言的输入逐字节相同、失败输入仍在断言处 panic — 最小修法：条件改为 `while i < bytes.len()` — 依据: §Ch4. 衔接声明
- [P3] §Ch3. 决策清单 — `boot/higher_half.rs` 的 Testability 条目声称 mock 可验证「签名与调用契约」，但同句已承认 `-> !` 使时序不可观察，仓库里的 `MockHigherHalf` 也只做类型层可实现性检查，入口 SP/PC/FP 契约实际由 QEMU 测试载体的 `kmain_verify` 验证 — 最小修法：该条改为「Mock 验证签名；调用契约由 QEMU 测试载体验证，`-> !` 使时序不可观察」 — 依据: §Ch3. 决策清单
- 删法: §Ch2 / os/kernel/src/lib.rs:BootWindows.as_slice 的哨兵槽整体换成 Option 数组；核对范围：os/ 全仓 BootWindows 的构造与消费点（check、Step 1 循环、宿主测试）以及 PhysRange 的 const 构造。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:fact#F1, body-ch12:§2.8
- §Ch1. 核心抽象 OK — body-ch12:§1.1, fact:fact#F3
- §Ch2. 四条不变量 OK — fact:fact#F1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F4, body-ch12:§2.2, body-ch12:§2.3
- §Ch4. 衔接声明 OK — body-ch12:§2.1, body-ch12:§2.7

## Probes
- CE-01: PASS — evidence: 表：failures 空、代码集 12 个 os/**/*.rs 文件（warnings 仅 CE-02/CE-05/CE-06/CE-08，无 FAIL）
- CE-06: PASS — evidence: 表：failures 空；新增抽象逐项核过：HugePages 有 5 个实现（x86_64、arm64、riscv64、Mock、Sim）、HigherHalf 有 4 个（三架构 + Mock），没有单实现单导入者的 trait；PageSize、PageSupport 封住字节/页混淆
- 减法棘轮: 本轮材料没有 ## SUBTRACTION-TABLE 可对账；新增抽象数量按代码集逐项核对（见 CE-06 行），没有占位行
- 教学概念: 设计文档本轮没有引入新词；J1–J4、L0–L10、Step 1–4 都是既有的镜像与建表代号
- 范围疑问: os/kernel/src/lib.rs:struct PreparedJump 捆的两个值已经分属 VirBytes 与 PhysBytes，newtype 本身就能防换位，它是 01 发送侧的间接层，不在本篇判定范围
- 范围疑问: os/kernel/src/lib.rs:fn arch_boot_impl 的 &KernelInfo 返回值在 os/ 内没有消费者（arch_boot_finish 丢弃，arch_boot_test 绑成 _info），是否归本篇请后续单元裁定

SUBAGENT WORK END
