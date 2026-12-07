<!-- wf5 {"body_sha": "4418e17eaab881d761689adeaca006bdac8beda67f3e8648d4e4d2a19bc7e3b2", "commit": "2a26e4bcb8d4701a6c3782be75a8b84dd2ac3c8c", "dispatch": "ses_wf501bootcode09design5be8a6d7a3ec", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kerninfo.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r09-48a96a5c/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r09-48a96a5c/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r09", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch3. 决策清单 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付"
- §Ch2. 四条不变量 RESOLVED — F-22ce872b1c42 — "UEFI 通路的来源记录由发送侧分类器直接写入 wire arena 的 source 分区"
- §Ch1. 核心抽象 RESOLVED — F-da29212d3b89 — "内核接手时只需要三份数据，外加一条衔接"

## Probes
- 删法: §Ch2 D-I3 + os/libs/minix-boot/src/boot_storage.rs:struct BootStorage — 试把五族「写入+提交」拆回裸数组加长度、删掉 fill_* 封锁：删后二次 fill 与「长度已写未提交」重新成为可表示状态，D-I3 的两个失败落点（第二次 fill panic / slice 活过 backing）失去运行期落点，语义覆盖减少，故不删。
- 删法: §Ch3 P-2 + os/libs/minix-boot/src/memmap_source.rs:struct RamAuthority — 试删 RamAuthority 让签名直接用 InputObjectId：删后「来源身份」与「RAM 权威」两个角色不可区分，tag 2 预留的第三类输入将来可被误当权威传入，被该类型封住的非法态重新出现，故不删。
- 概念账: 全文只把本单元禁用词换成规则指定的「衔接／通路」，未引入同义第二词；「衔接」（01/02 分界）与「交接」（handoff）两义分工稳定，读者不必背两套词汇。
- 棘轮对账: 我的必读集不含 SUBTRACTION-TABLE（该表属 design-review 证据，不在必读清单）；改用代码清点：本篇新增 trait 2 个（FileLoader 有 2 个生产实现加 1 个测试替身，KernelInfoView 有 2 个实现），newtype/类型 4 个（RamAuthority、BootStorage、BootReport、ValidatedKernelImage）均有 2 个以上调用点或封住可命名非法态，无占位项，无单实现单导入 trait。
- 回读: 把 Ch1「三份数据+一条衔接」与 Ch2 D-I1–I4、Ch3 P-1–P-8、Ch4 五条分工对读；D-I3 的五类表对应 P-5 的 BootStorage，D-I4 的四处校验与代码中 arch_boot_finish 的 validate_before_tables/check_boot_postconditions、v1 解码后的 validate_requiring_sources/check_boot_postconditions、kmain 入口再校验的顺序一致，未见矛盾。
- 结构判定: 设计 49 行、8 条决策；无「为将来」预留的扩展点（FileLoader 的 U-Boot 实现与 run_self_boot 的两个 arch 面都是现用调用点），不判提前抽象；本轮 diff 只换词，载荷形状与 01/02 分工未变，Rewrite 底线无问题。

SUBAGENT WORK END
