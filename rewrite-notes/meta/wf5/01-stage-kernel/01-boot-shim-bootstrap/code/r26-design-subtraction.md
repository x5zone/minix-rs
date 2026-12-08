<!-- wf5 {"body_sha": "5d2646d976cc935de24f7c9a76588778cb9486e749a9baddd9fb06521ec3b6b5", "commit": "06584dd7bbf57066144a5b57a2918f38b9cb92bd", "dispatch": "ses_wf501bootcode26designd8559a1c9d86", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r26-01f7904b/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r26-01f7904b/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r26", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明 与 fact:fact#F1、fact:fact#F5、body-ch12:§1、body-ch12:§2；五个位置互不矛盾，P-1..P-8 各有一条理由与一个可解析落点。
- §Ch1. 核心抽象 OK — 对照 fact:fact#F1、fact:fact#F5、body-ch12:§1.1 与 §01-design.v4；三份数据加一条衔接的划分与接收对象一一对应，内存表的两条 [ARCH] 说明（按通路保留或标记、4 GiB 截断）与 kernel_info.rs 的同类标注一致。
- §Ch2. 四条不变量 OK — 对照 fact:fact#F2、body-ch12:§1.2、body-ch12:§2.0 与 §Ch1. 核心抽象；D-I1..D-I4 分别落在 handoff_v1.rs 的布局守卫、kernel_info.rs 的覆盖审计、boot_storage.rs 的提交前缀与 kernel/src/lib.rs 的调用顺序上。
- §Ch3. 决策清单 OK — 对照 fact:fact#F3、fact:fact#F4、body-ch12:§2.2 与 §Ch2. 四条不变量；P-1..P-8 的落点在同一代码集内逐名可解析，未发现可整块删除且语义覆盖不减的决策。
- §Ch4. 衔接声明 OK — 对照 fact:pre、body-ch12:§1.0 与 §01-design.v4；01/02 分界、UEFI 发送面各落点、U-Boot 通路的审计时机与 head.S 边界均与 C 源和 os/ 代码一致。
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS，按 U-Boot 交接序列交付"

## Probes
- CE-01: PASS — evidence: 表：failures 为空；CE-01 不在 warnings（CE-02/CE-05/CE-06/CE-08）中。
- 删法: §Ch1–§Ch4 与代码集（loader.rs、bootface_common.rs、misc.rs、boot_params.rs、boot_storage.rs、handoff_v1.rs、kernel_info.rs、memmap_source.rs、kinfo.rs）逐项问过「整块删」：FileLoader 有 UEFI 与 U-Boot 两个真实实现，不判内联；BootReport 与 KernelInfo 只差 authority，但合并会把发送侧权威变成结构字段，设计已给独立理由；RamAuthority 独立枚举已被作者豁免；ValidationLevel 三态各封住一个可命名组合；没有发现删除后语义覆盖不减的抽象。
- 可删项: os/boot-shim/src/loader.rs:KernelImage::layout 无调用者（只有 ValidatedKernelImage::layout 被用），Deref 已提供字段访问；os/libs/minix-boot/src/memmap_source.rs:SourceRange::len 无调用者。两者是记录级 API 面，不影响本轮判定。
- 结构判定: 取件面按 UEFI×2 / U-Boot shim / 直核 riscv64 / 直核 aarch64 分叉而载荷形状同一（§Ch3. 决策清单 P-6），[ARCH] 在文档、设计与代码三处口径一致（kernel_info.rs、kinfo.rs、boot_params.rs、bootface_common.rs 均带标注）。
- 回读: D-I4 的顺序与 kernel/src/lib.rs:228-229、756-757、1876-1878 一致；§Ch4. 衔接声明 的 prepare_and_enter_kernel_image、pair_and_classify、cross_validate_config_dtb、assert_bootstrap_outside_memmap、enter_kernel_image_v1 在 boot-shim 中逐名可解析。
- 作者豁免: F-cbb008bef456（RamAuthority 薄 newtype）按派发提示不再重报。

SUBAGENT WORK END
