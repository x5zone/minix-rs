<!-- wf5 {"body_sha": "085b8398f402379af63c8daeb7f93a0cf6523ce83f29c9bb69c49a9cce930e32", "commit": "5405056b57c0e21abe013b0089ddb8c53d80f831", "dispatch": "ses_wf501bootcode59design9ee4a76733ff", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r59-9d77b5d4/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r59-9d77b5d4/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r59", "rules": "cb5d24b8090a580e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F1, body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F2, fact:fact#F5, body-ch12:§1.2, body-ch12:§2.2
- §Ch3. 决策清单 OK — §Ch1. 核心抽象, fact:fact#F4, fact:fact#F5, body-ch12:§2
- §Ch4. 衔接声明 OK — §Ch2. 四条不变量, fact:fact#非主线, body-ch12:§1.2

## Probes
- 删法: §Ch1/§Ch3 — 逐项问过「整块删」：P-2 RamAuthority 闭合双变体枚举、P-6-A FileBytes、P-6-B AddressDomain::Virtual 三处可删候选均已被作者豁免或承载 fail-closed 合同；本代码集（9 个 os/**/*.rs）无 Deref/DerefMut/as_report/单行转发族残留，FileBytes::into_owned 在 uefi_helpers.rs:925 有生产调用，删不得。
- 回读: D-I4 与 os/kernel/src/lib.rs:227、:749、:1862 的 validate_before_tables / validate_requiring_sources + check_boot_postconditions 调用序逐条对上，「校验先于消费」三面一致；§Ch3 P-7 的 32B/五字段+_padding 与 kinfo.rs:55 的布局断言一致。
- 结构判定: 五个位置全给 verdict；无新增 P0/P1/P2，已知减法候选已豁免，故零 finding。
- CE-01: PASS — evidence: 表：CE 机械层 failures=[]、freeze_failures=[]；9 个 os/**/*.rs 文件无 CE-01 失败。

SUBAGENT WORK END
