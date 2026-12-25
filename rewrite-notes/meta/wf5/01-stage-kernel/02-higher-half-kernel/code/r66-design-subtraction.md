<!-- wf5 {"body_sha": "67a7b54963f50505930f9c0d21c9b76dbba6a816f2f838d5d07afe4699361cab", "commit": "849e40ff15a0c2d08ddaa2743f30b615b8242be9", "dispatch": "ses_wf502highecode66designb3ce925a1d77", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r66-f1dd3f8b/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r66-f1dd3f8b/inputs/body-ch12-6b123ce0.md": 1.0}, "role": "design-subtraction", "round": "r66", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "6b123ce08d0fdcdd5e581d07551e318c6b40f058a0bc995a1758b8a055275225", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

（无）

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明、fact:fact#F1、fact:fact#F3、body-ch12:§2.1、body-ch12:§2.2、body-ch12:§2.4
- §Ch1. 核心抽象 OK — 对照 §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）、§Ch2. 四条不变量、body-ch12:§1.1、fact:fact#F3
- §Ch2. 四条不变量 OK — 对照 §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）、fact:fact#F1、fact:fact#F3、fact:fact#F4、body-ch12:§1.2、body-ch12:§2.2A 两段式布局：unpaged 段与高半段、body-ch12:§2.3
- §Ch3. 决策清单 OK — 对照 §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）、fact:fact#F1、fact:fact#F2、fact:fact#F4、body-ch12:§2.2、body-ch12:§2.5
- §Ch4. 衔接声明 OK — 对照 §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）、body-ch12:§2.4、body-ch12:§2.5、body-ch12:§2.8

## Probes

- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs 文件；"failures": []；"freeze_failures": []（warnings CE-02/CE-05/CE-06/CE-08 非 failures）
- 删法: 逐项核对 §Ch3 M-1..M-11 与本篇代码集：HigherHalf（3 架构 + Mock）、HugePages（3 架构 + Mock/Sim）均多实现，不能内联；PageSize 封住字节/页/位移混淆并拒绝非法尺寸；BootWindows、PlacementPool、SelfBootParams、BootPageSupport、ModuleCandidate 均有真实调用点并封住倒序或未类型化入参；init_boot_pt_alloc 是 28 处调用点的 fresh 语义别名，转发到 resume(base, base, end)，删除只会令调用点重复 base，保留合理。未发现可整块删除且语义覆盖不减的构件。
- 教学概念账: 四时刻（链接/装载/映射/进入）、J1–J4 与 Step1/2/2b/2c/3/4 均对应真实 C 机制或失败落点；未见能用既有概念表达却另造新词的多余概念，M-1..M-11 已覆盖新增 trait/newtype/间接层。
- 减法族: 对本篇代码集 rg 核对 impl.*Deref 与 fn ...(&self)，仅见 BootAlloc::snapshot/region/next/used_bytes/alloc、SegmentIter::ehdr、KernelInfo 校验与访问器、PageSupport/BootPageSupport 访问器，均有多处真实调用点；无 Deref/DerefMut/as_report、无仅为对称而存在的 newtype、无单实现单导入者 trait。
- ACC 对照: design.v4 两处 [ARCH]（最小恒等窗口；Step 1 supervisor-only、仅设备窗口 DEVICE）与 os/kernel/src/lib.rs 983-984 的代码 [ARCH] 口径一致，M-11 三档与 delta 列齐全；FW_PAYLOAD 直核形态的 [ARCH] 已由 01-design.v4 的 P-6 认领，不在本篇重复。
- 未读懂处: 无；设计正文每个锚点均在必读代码集中找到对应符号、常量或测试（含 check-layout.sh L0–L10、gates.rs 宿主测试名、三份 .ld 的 ASSERT 与头注）。
- 措辞建议: design 文本出现「腿」（direct-core 腿 / v1 resume 腿 / 三条启动腿），按本轮规则属 meta 中间产物的措辞建议，不写成 finding；面向读者的正文可统一为「分支/路径」。
- 范围疑问: lib.rs 的 [ARCH: kernel-text-rx]（harden_kernel_text）与 [ARCH: mmio-device] 未在 02-design.v4 出现，疑分属 07 运行期映射与架构篇，未按本篇 finding 判。
- 结构判定: 五个位置（总纲 §02-design.v4 与 Ch1–Ch4）各有独立契约内容并互相指路，无冗余章节或需合并的位置。

SUBAGENT WORK END
