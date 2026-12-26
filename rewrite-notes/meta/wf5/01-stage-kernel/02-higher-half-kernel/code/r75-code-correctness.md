<!-- wf5 {"body_sha": "0c90113d3bd3204088f64ffd84eaa1867f9b8de2e1b488ba2cd739590211f166", "commit": "d81168c473ee2889cca77ced91240a4c3355e54a", "dispatch": "ses_wf502highecode75codec1ef8b7c0caff", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r75-3692044b/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r75-3692044b/inputs/body-ch12-077d9adc.md": 1.0}, "role": "code-correctness", "round": "r75", "rules": "bd09d2a4b7ff84ca", "unit": "code", "upstream": {"body-ch12": "077d9adce7c1aba6efb168d022d9a9c9fc51005a1c43b6c22dffb94e59a5eefb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
反例: §02-design.v4 — 构造越过 IDENTITY_MAP_END 的 BootWindows 窗口时，BootWindows::check 只查物理上界，随后 Step 1 的 boot VA ceiling 断言仍将其拦下（对应宿主负例 build_bootstrap_root_rejects_window_past_va_ceiling），未能得到绕过高半映射保护的装载反例；三份 .ld 的 AT() 平移一致、ELF 段无回绕路径亦未见会错点。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§1.2, fact:fact#F1, body-ch12:§2.2A 两段式布局：unpaged 段与高半段
- §Ch1. 核心抽象 OK — §Ch1. 核心抽象, body-ch12:§1.1
- §Ch2. 四条不变量 OK — §Ch2. 四条不变量, fact:fact#F1, fact:fact#F2, fact:fact#F3, body-ch12:§2.3
- §Ch3. 决策清单 OK — §Ch3. 决策清单, fact:fact#F3, fact:fact#F4, body-ch12:§2.4, body-ch12:§2.5
- §Ch4. 衔接声明 OK — §Ch4. 衔接声明, body-ch12:§1.3, body-ch12:§2.4, body-ch12:§2.7

## Probes
- CE-01: PASS — evidence: 表：failures=[]，warnings=[CE-02,CE-05,CE-06,CE-08]，freeze_failures=[]（CE-01/CE-03/CE-04 机械层无 FAIL）
- 核对范围: 读全 18 个必读代码文件与 design/fact/body-ch12；逐条核对 J1–J4、M-1–M-11、三份 .ld 的 PT_LOAD 平移与 2 MiB 收口、check-layout.sh L0–L10、BootWindows/PageSize/BootAlloc/HigherHalf/store_kernel_info 与 .bss 落地路径
- 结构判定: 设计文档所述代码落点、常量、测试名与负例均能在冻结源码中复核，未发现设计-代码不一致或正确性反例

SUBAGENT WORK END
