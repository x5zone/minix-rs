<!-- wf5 {"body_sha": "0429491b1cb36b3a10477057e6b7108d6f817112dcb5bda2778f35b982151b26", "commit": "77e0901bfb9efa4eb4bbb2ae038caf2ba1165a3e", "dispatch": "ses_wf501bootcode89design9ec9a91d5487", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r89-6874ef6b/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r89-6874ef6b/inputs/body-ch12-ffb20015.md": 1.0}, "role": "design-subtraction", "round": "r89", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
（无）

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F4, body-ch12:§1.3
- §Ch1. 核心抽象 OK — fact:fact#F1, fact:fact#F5, body-ch12:§2.2
- §Ch2. 四条不变量 OK — fact:fact#F2, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — fact:fact#F5, body-ch12:§2.2, fact:fact#F4
- §Ch4. 衔接声明 OK — fact:fact#F3, fact:fact#F4, body-ch12:§1.0

## Probes
- 删法: §Ch3. 决策清单 P-6（loader.rs:FileLoader，另核 boot_storage.rs:BootStorage 与 kernel_info.rs:KernelInfo）—— 全仓 4 处 impl FileLoader（UefiFileLoader、UbootFileLoader 两个生产实现 + loader.rs 内两个测试替身）、四个生产装载调用点；删掉 trait 只会在两条取件腿各复制一份装载循环。KernelInfo 内嵌 BootReport 让九个字段只有一份，拆开反而多一份；五个 fill_* 方法的提交位删掉会退回「长度已写、尚未提交」的半步状态。三者都没有「删后语义覆盖不减」的整块替代，判保留。
- CE-01: PASS — evidence: 表：failures=[]；warnings CE-02/CE-05/CE-06/CE-08，无 FAIL 行。
- 减法对账: 设计 v4 没有 `## SUBTRACTION-TABLE` 小节，无法按行数机械对账；改按 P-1..P-8 与代码内 [ARCH] 标签逐项核对：FileLoader/FileBytes 归 P-6、P-6-A，BootStorage/BootReport 归 P-5 与 Ch1.3，BootHandoffV1 与两个 CAP 归 P-1，SourceRecord/RamAuthority 归 P-2、P-4，KinfoStruct 归 P-7，normalize_param_buf 归 P-8，未发现漏记的新 trait/newtype。
- ARCH 对账: 代码内 12 处 [ARCH] 标注（loader FileLoader、run_self_boot、kinfo_payload、KinfoStruct.user_sp、boot_params、BootStorage/BootReport 四处、handoff_v1、push_span、GET_KINFO）都能在设计 Ch1、D-I2 与 P-1/P-5/P-6/P-7/P-8 找到同口径标签，没有只在代码一侧出现的 ARCH。
- 核对范围: 按 scope 裁决逐符号核对 loader（FileLoader/FileBytes/三个函数）、run_self_boot、getinfo_kinfo/kinfo_payload、boot_params 三符号、boot_storage 七符号、handoff_v1 六符号、kernel_info 七符号、memmap_source 九符号、kinfo 的七个字段；范围外符号（如 KernelLoadResult、MapCounts、ReservationIntent）读过但未写 finding。
- 豁免复核: 作者已豁免的三项（P-2 RamAuthority、P-6-A FileBytes 与 Cow、P-6-B AddressDomain::Virtual）本轮未重报，也没有据此改动设计结论。
- 三架构: FileLoader 的两个生产实现分别落在 UEFI 与 U-Boot 取件腿，run_self_boot 把架构常量收进 SelfBootParams，两条直核面共用同一流程与同一载荷形状；通用层没有出现把某一架构机制写进接口的迹象。
- 设计-代码: 逐条核过 D-I1..D-I4 与 P-1..P-8 的当前落点（含 BootReport 九字段只存一份、authority_has_source_record 只比 input_object、validate_view 两级、filled-prefix 单次提交、两个 CAP、KinfoStruct 32 B），未发现契约文字与代码行为相反或遗漏；本角色不判 unsafe 前提、不判测试有效性。

SUBAGENT WORK END
