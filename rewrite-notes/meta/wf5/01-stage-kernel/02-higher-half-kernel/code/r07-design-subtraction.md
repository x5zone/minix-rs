<!-- wf5 {"body_sha": "fffaf4f8c8647e48e51722fb6acb3b4802cdfd92bedbac9088d81e98fdfbe518", "commit": "1533131e0c749b9a8ba0fccd767f9c9661d7384a", "dispatch": "ses_wf502highecode07design6be3e33802dc", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "os/qemu-tests/run_all.sh": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r07-12cfb18b/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r07-12cfb18b/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r07", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — 标注口径称 `os/arch/src/lib.rs:BOOT_IDENTITY_MAP_END` 的英文标记已改为 “minimal boot identity windows / supervisor-only flags”，但该处实际是中文标记 `[ARCH: boot 最小恒等窗口；跨镜像通路不再铺低 4 GiB]`（只记窗口范围），且 `os/kernel/src/lib.rs` 的标记原文还含 `/DEVICE`。 — 把设计句改成逐处准确引用（os/arch 只覆盖窗口范围；os/kernel 的标记原文为含 DEVICE 的那句），或把 os/arch 的标记补成与 Step 1 同口径。 — 依据: body-ch12:§2.4
- [P3] §Ch3. 决策清单 — 轮次说明与 M-11 的 delta 仍写“M-11 新增，回应 F-82e25ab2255e（本轮新增）”，而本轮 M-11 是因 F-66dfbb80510e 把 PDE 标志并入，delta 没有记录本轮改变了什么、为什么更好。 — 把 M-11 行的 delta 改为本轮的实际变化（如“扩写：并入 Step 1 的 PDE 标志偏离，回应 F-66dfbb80510e”），并同步开头一句。 — 依据: §Ch3. 决策清单

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, body-ch12:§2.1, body-ch12:§2.4
- §Ch3. 决策清单 RESOLVED — F-66dfbb80510e — "未登记空洞保持可缓存的前提是运行期没有访问者，当前没有运行期断言"
- §Ch4. 衔接声明 OK — fact:fact#F2, body-ch12:§2.2A, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：failures=[]，freeze_failures=[]（warnings 仅 CE-02/CE-05/CE-06/CE-08 的 REPORT 项）
- 删法: os/arch/src/arch/paging_ext.rs:PageSupport（size+supported 私有字段与两个 const getter）——读点只在 BootPageSupport::validate、boot_policy 与 boot_dm，换成 (PageSize, bool) 元组后调用处退化为 .0/.1，可读性净下降，判保留；同轮核到 PageSize、BootPageSupport、BootWindows、BootAlloc、PlacementPool、ModuleCandidate、ModuleReject、PreparedJump、HugePages、HigherHalf、resume_additive 均有私有不变量、多实现或多调用点，没有可整块删除的项。
- 可删句: 无（§Ch2 的窗口校验句与 §Ch4 的 module_gate 括注都在解释判据来源，删掉后读者要回读代码才能重建结论）。
- 结构判定: Ch1 索引 / Ch2 契约 / Ch3 决策 / Ch4 边界四层完整，无重复整章或空章；§Ch2 的 [ARCH] 段与 M-11 是同一偏离的两处记录，分工（契约 vs 决策）应当保留。
- 范围疑问: 派发提示提到的 test-scope/qemu-scope 裁决文件未出现在本轮运行目录；回归门范围按 os/qemu-tests/run_all.sh 与 check-layout.sh 的接入现状核对（check-layout.sh 确实未被 run_all.sh 或 CI 调用）。

SUBAGENT WORK END
