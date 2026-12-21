<!-- wf5 {"body_sha": "4123dde080f2500ff1abb7189e804b65bcff8b491b75cc9e4b6fc9cbefb7ed82", "commit": "a660a6708939c0a2254b0992b5359c7781cba8cd", "dispatch": "ses_wf502highecode59codeca236fb115038", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r59-1e5072e2/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r59-1e5072e2/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r59", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P3] §02-design.v4 — 状态行称「测试模块不保留未使用导入」，但 os/arch/src/arch/paging_ext.rs 的 bad_base_arch 测试模块从 super::super 导入了 BootPageSupport，该模块内没有任何使用（只用到 detect_boot_page_support、PageSupportError、HugePages、PageSize） — 从该 use 列表删除 BootPageSupport，或在该模块内实际使用它 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- [P3] §Ch2. 四条不变量 — check_boot_postconditions 的方法文档与前置注释都只声明 4 GiB 下界这一项检查，但函数体在它之后还有一条 kern_virt_base > kern_phys_base 断言（test_boot_postconditions_reject_inverted_base_pair 已钉住），本设计 §Ch2 也把它列为拒绝条件，注释与实现脱节 — 把方法文档与前置注释补上这条已生效的后置条件，或把第二条断言移到说明它的注释之后 — 依据: §Ch2. 四条不变量

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:fact#F1, body-ch12:§2.4
- §Ch1. 核心抽象 OK — body-ch12:§1.2
- §Ch2. 四条不变量 OK — fact:fact#F1, body-ch12:§2.5
- §Ch3. 决策清单 OK — body-ch12:§2.2
- §Ch4. 衔接声明 OK — body-ch12:§1.3

## Probes

- CE-01: PASS — evidence: 表：failures 为空；warnings CE-02/CE-05/CE-06/CE-08。
- 反例: §Ch2 J2（os/kernel-image/x86_64.ld:ASSERT）— 试证「KERN_SIZE 由链接期 ASSERT 保证」不成立：三份 ASSERT 只查上界与 2 MiB 取模，跨距小于 KERN_SIZE 时仍可链接；J2 已把 L9（实测跨距等于 KERN_SIZE）列为判据，故该反例不构成 finding。
- 回读: §Ch2 J2 的 L7 判据钉的是入口栈（kernel_boot_stack_top 等于 __bss_end），kmain 的初始栈顶是收口后的 __image_end（derive_kern_stack_top 派生）；两者分工见 os/libs/minix-boot/src/kernel_info.rs 与 body-ch12 §2.5，J2 的 L5/L9 覆盖后者。
- 核对范围: 18 个必读文件全读；J1–J4 逐条对到 os/kernel-image 的三份 .ld、os/kernel/src 的 lib.rs、boot_alloc.rs、boot/higher_half.rs、arch/riscv64/higher_half.rs 与 os/libs 的 minix-boot、minix-elf；CE 机械层只引用引擎表。

SUBAGENT WORK END
