<!-- wf5 {"body_sha": "6211b4aa96376a5b355ec4d5acf90743f12dfce4240e29335e8f382ee17126e0", "commit": "bb2a1d9eb673f940a5b5d8b9d32deda59146356f", "dispatch": "ses_wf502highecode49design036f939c94d8", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r49-eaf80b74/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r49-eaf80b74/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r49", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — 第 2 段起的注记把代码注释与测试名再抄了一遍，且同一事实重复（「`PageSize::try_as_usize` 的 `None` 臂只在 32 位目标可达」与「`try_as_usize` 的 `None` 臂仅 32 位可达」各写一次；`kern_virt_base > kern_phys_base` 的守卫先按 riscv64 `checked_sub(...).expect(...)` 说一次、又按 `check_boot_postconditions` 说一次） → 具体替代：只保留两段 [ARCH] 块、「窗口校验」的唯一性一句和合并后的守卫句（`check_boot_postconditions` 拒绝 `kern_virt_base <= kern_phys_base`，宿主负例已钉住，riscv64 跳转里的 `expect` 因此只是静态守卫），其余纯实现注记（`MockPaging` 的 enable 记录、`image_bump_alloc` 的两个拒绝、`dtb_bounded` 溢出、`SelfBootParams` 对 `KERN_SIZE` 的引用等）移回对应代码注释；被删事实各有具名宿主测试或代码注释作为唯一 owner，语义覆盖不减 → 最小修法：删重复句，纯实现注记移出设计文档 → 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- [P3] §Ch4. 衔接声明 — `PlacementPool` 的文档注释声称「把 name-pool 地址与 bump 界对调是类型错误」，但五个字段全是 `u64`，对调照常编译 → 具体替代：删掉这句声明，改为「命名字段让调用点自解释；编译器不区分这些 `u64`」，结构体保留（参数包仍缩短 `place_modules` 的签名），语义覆盖不减（真正的坐标区分只由 `PreparedJump` 的 `VirBytes`/`PhysBytes` 承担） → 最小修法：改 `os/kernel-image/src/bootface_common.rs` 中 `PlacementPool` 的注释一句 → 依据: §Ch4. 衔接声明, §Ch2. 四条不变量

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch1. 核心抽象 OK — §02-design.v4, §Ch1. 核心抽象, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §02-design.v4, §Ch2. 四条不变量, fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — §02-design.v4, §Ch3. 决策清单, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2
- §Ch4. 衔接声明 OK — §02-design.v4, §Ch4. 衔接声明, fact:fact#F4, body-ch12:§1.3

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件；"failures": []；warnings 为 CE-02/CE-05/CE-06/CE-08，不含 CE-01
- 删法: §Ch2. 四条不变量 / os/kernel-image/src/bootface_common.rs:PlacementPool — 两个候选：Ch2 注记段合并重复事实、PlacementPool 删去不成立的类型安全声明；语义覆盖均不减，其余族（HugePages 六实现、HigherHalf 四实现、BootAlloc 的六个自由函数转发各有多个真实调用点）保留
- 结构判定: Ch1 只是索引（四时刻已在 Ch2 表的「时刻」列），因设计节名与教程章名一一对应而保留，不另报
- 范围疑问: os/kernel/src/lib.rs:harden_kernel_text 的 `const MIB_2: u64 = 2 << 20` 与 Ch2「2 MiB 粒度以 DEV_PIECE 为唯一来源」口径不一致；该符号疑属 kernel-text-rx 篇，留给该篇判
- 减法棘轮: 被审设计文档未附 SUBTRACTION-TABLE，无法按行对账；改为逐族核对新增抽象（PageSize、PageSupport、BootPageSupport、HugePages 扩展、HigherHalf、BootAlloc、ImageBump、BootWindows、PlacementPool、SelfBootParams、PreparedJump），仅 PlacementPool 未兑现其声称的类型区分

SUBAGENT WORK END
