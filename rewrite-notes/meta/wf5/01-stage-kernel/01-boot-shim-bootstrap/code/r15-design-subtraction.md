<!-- wf5 {"body_sha": "4b6c28d3343294334607b7998e74a98440d6c090cd68904f3995e13f0f95d813", "commit": "183a954ed974389a84d008c718a53938809cb6fc", "dispatch": "ses_wf501bootcode15designe7cd50f54354", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r15-fff7e440/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r15-fff7e440/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r15", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch3. 决策清单 — P-6 的 `[ARCH: 取件面按腿分叉（UEFI×2 / U-Boot shim / 直核 riscv64 / 直核 aarch64）...]` 用禁用词「腿」指启动通路，改成 `[ARCH: 取件面按启动路径分叉（UEFI×2 / U-Boot shim / 直核 riscv64 / 直核 aarch64），载荷形状同一；Minix3 只有 i386 与 earm 两条]` 后，取件面按路径分叉、载荷形状同一、「Minix3 只有两条」三类语义分毫未减，FileLoader/run_self_boot 的共用落点也不变 — 最小修法：把 P-6 注记里的「按腿分叉」改为「按启动路径分叉」，其余字不动 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch2. 四条不变量 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch4. 衔接声明 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, §Ch1. 核心抽象
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, §Ch1. 核心抽象
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS"
- §Ch3. 决策清单 RESOLVED — F-0df3b71b45c4 — "C 侧没有这个所有者类型"
- §Ch3. 决策清单 RESOLVED — F-db8ac91a65e2 — "权威域比输入对象域**窄**"

## Probes
- CE-01: PASS — evidence: 表：failures=[]、freeze_failures=[]，CE-01 不在 warnings([CE-02, CE-05, CE-06, CE-08])
- 删法: loader.rs:trait FileLoader — 不可删：UEFI×2 与 U-Boot shim 三个 impl 行为不同且各有真实调用点，单 trait 多实现成立；boot_storage.rs:MapCounts — 保留，两个 usize 改用具名字段是为避免 memmap/reserved 位置对调，删掉会退回易错的位置参数；memmap_source.rs:RamAuthority — 闭合双变体枚举，作者已豁免薄 newtype 疑虑，不再重报。
- 回读: 必读集全部 100% 读完：01-design.v4.md 全文 49 行、fact 93 行、body-ch12 228 行、main.c 522 行、pre_init.c 243 行、loader.rs 1482 行、bootface_common.rs 551 行、misc.rs 5016 行、boot_params.rs 345 行、boot_storage.rs 537 行、handoff_v1.rs 743 行、kernel_info.rs 1374 行、memmap_source.rs 3627 行、kinfo.rs 69 行；禁用词仅 P-6「按腿分叉」一处，其余「通路/衔接」已按 F-06 修复到位；[ARCH] 三处（设计/正文 §1.3/代码 @c-anchor）口径一致。

SUBAGENT WORK END
