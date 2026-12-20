<!-- wf5 {"body_sha": "453a6c3ef3442d35a2c082b5c6fcce131a7ad5e3939bc8bf5842e9a62817adbe", "commit": "509e3a1add5de98f0a234df01feaa02cf9b78499", "dispatch": "ses_wf502highecode38design2600521f5692", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r38-3e718f23/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r38-3e718f23/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r38", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F3, body-ch12:§1, body-ch12:§2.8
- §Ch1. 核心抽象 OK — 依据: body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.4
- §Ch3. 决策清单 OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.5
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.8

## Probes
- CE-01: PASS — evidence: 表：{"failures": [], "warnings": ["CE-02","CE-05","CE-06","CE-08"], "freeze_failures": []}
- 删法: §Ch2:23 CheckedWindows token 已整块删除（全仓 rg 无残留），BootWindows::check(phys_addr_limit) 是唯一平台物理上界校验、三个生产调用点各传一次；同族包装层已核：PageSupport/BootPageSupport 的取值器均有仓内读者，BootAlloc 的 region/next/used_bytes 分别被 dm_coverage、enter_kernel_image_v1、vm_handoff 消费，无第二层残留可删。
- 结构判定: CE-06 无 FAIL：HugePages 有 5 个实现（x86_64/aarch64/riscv64/vm sim/mock）与多调用点，HigherHalf 有 3 个生产实现 + mock、2 个导入者，都不满足「单实现 + 单导入者」内联判据；PageSize/PageSupport/BootPageSupport/PlacementPool/SelfBootParams/PreparedJump/BootWindows 各自封住一个可命名非法态或消除位置参数错配，没有可整块删除的抽象。
- 已知限制核对: PageSize::try_as_usize 的 None 臂只在 32 位目标可达（5 个调用点均为 64 位目标），设计 §Ch2 已明记为已知限制，属 64 位 API 契约，保留。
- [ARCH] 族核对: 02 认领的两条（boot 最小恒等窗口、Step 1 supervisor-only/仅设备窗口 DEVICE）在设计 Ch2、M-11 与代码 lib.rs 三处口径一致；代码集里其余 [ARCH]（bootface FW_PAYLOAD、kernel-text-rx、gate-semantics、BKL release point 等）分别属 01 篇或后续篇目，未被 02 设计认领，未计 finding。

SUBAGENT WORK END
