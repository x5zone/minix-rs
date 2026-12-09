<!-- wf5 {"body_sha": "93c27bbeb07668a1d55edbda133754b51d1d6bb334bf0280e39a064bbac6e883", "commit": "7d64489af1443de1a36debb0c81c198f2903a53e", "dispatch": "ses_wf501bootcode30design6fcd8ebd008c", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r30-9084c258/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r30-9084c258/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r30", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
删法: §Ch1. 核心抽象 / §Ch2. 四条不变量 / §Ch3. 决策清单（P-1…P-8）与 9 个代码集文件已通读核对 — KernelInfo 与 BootReport 收成一层（KernelInfo { report: BootReport<'static>, authority }），九个交接字段只在 BootReport 定义一次，as_report 退化为一次结构拷贝，权威仍只在接收侧绑定；同一轮里 FileLoader 的字节载体也可由标准 Cow 取代自写 FileBytes。
- [P1] §Ch3. 决策清单 — P-6 的取件收敛把 FileLoader 的字节载体定为自写的 FileBytes，但它与 alloc::borrow::Cow<'a, [u8]> 同构：Borrowed(&'a [u8]) / Owned(Vec<u8>) 一一对应，as_slice 即 as_ref，into_owned 即 Cow::into_owned，类型没有封住 Cow 之外的任何非法态，「两条链的契约」只是注释而不是类型约束。 — 最小修法：删掉 FileBytes 及其 impl，FileLoader::read/read_required、load_boot_modules_into、UEFI 与 U-Boot 两个实现及 opensbi_helpers 的 Borrowed 断言改用 Cow<'a, [u8]>（as_slice()→as_ref()），语义覆盖不减。 — 依据: §01-design.v4, §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: fact:pre, body-ch12:§1
- §Ch1. 核心抽象 OPEN — F-23a9759d43bb — 交接结构仍写成「字段近乎相同」且 as_report 是「逐字段借用」，与代码的 report 嵌套 + Deref 不符
- §Ch2. 四条不变量 OPEN — F-79642cda0dc1 — D-I4 仍保留 ValidationLevel::Standard 与 KernelInfo::validate，代码里两者已删除
- §Ch3. 决策清单 OPEN — 依据: §01-design.v4
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS"

## Probes
- CE-01: PASS — evidence: 表：机械层 failures 为空；warnings CE-02/CE-05/CE-06/CE-08，无 FAIL 项

SUBAGENT WORK END
