<!-- wf5 {"body_sha": "0c9f62047c6b73edef358ee7e3427b9b5795349ad85621d9baca93e8a62a5d2a", "commit": "177a2a7d3bd8990d83a37a2996a0b790889f2f7c", "dispatch": "ses_wf502highecode48designcf2d0060eb97", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r48-ac96f3ae/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r48-ac96f3ae/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r48", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
- 删法: §Ch2. 四条不变量 / os/kernel/src/lib.rs:BootWindows 族（new/push/push_2m/windows/check）— 已核整族：唯一减法候选是去掉 len、push 扫首个空槽、windows 直接 flatten（Option 已是占用真源）；只省一个字段与前缀不变量，无外部行为风险，属 D 类，不报 finding。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F3, body-ch12:§2.1
- §Ch1. 核心抽象 OK — body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F4, body-ch12:§2.4
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F3, body-ch12:§2.3
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.8

## Probes
- CE-01: PASS — evidence: 表：failures=[]（代码集 12 个 os/**/*.rs；build.rs 是宿主构建脚本）
- CE-02: REPORT — evidence: 表：warnings 含 CE-02；errno 语义判断属 design-review 轴，本角色不判
- CE-03: PASS — evidence: 表：failures=[]（通用层无硬件机制）
- CE-04: PASS — evidence: 表：failures=[]（Rc/RefCell 机械检查）
- CE-05: REPORT — evidence: 表：warnings 含 CE-05；三档可追溯性属 design-review 轴
- CE-06: PASS — evidence: 本角色独立判定：代码集新增 trait 仅 HugePages（6 个 impl）与 HigherHalf（4 个 impl），均有真实调用点；无单实现加单导入者的 trait 可内联
- CE-08: REPORT — evidence: 表：warnings 含 CE-08；测试真断言属 test-audit 轴
- 减法棘轮: 本轮无新增抽象提案（M-11 是窗口范围与 PDE 标志的决定，不是新类型或间接层）；代码集新增项均有一个以上的实现或调用点。
- 范围疑问: os/kernel/src/lib.rs:identity_device_windows 的 [ARCH: mmio-device] 由 04-platform-discovery.md 承载，不在本设计的 [ARCH] 清单里；本设计只对 Step 1 的 supervisor-only 与 DEVICE 偏离给 [ARCH]，两者口径不冲突。

SUBAGENT WORK END
