<!-- wf5 {"body_sha": "87f4e98b5a8cc60f75476d27c83bbef1a690ebd3313b67c33b55f0e04e65452e", "commit": "385dbc89d4cd58730e6abde838a976479394a842", "dispatch": "ses_wf501bootcode99design8b7f69f329f4", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r99-5113d328/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r99-5113d328/inputs/body-ch12-ffb20015.md": 1.0}, "role": "design-subtraction", "round": "r99", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch1. 核心抽象 — `KernelInfo::source_audit` 是 `#[cfg(test)]` 下单行转发 `audit_source_coverage` 的测试专用方法，唯一调用者是同文件的 `test_validate_accepts_covering_source_records`，生产路径没有入口 — 删掉该方法，在测试里直接调用 `crate::memmap_source::audit_source_coverage(info.report.memmap, info.report.reserved_regions, info.report.source_records)` 并断言 `is_ok()`，语义覆盖不减 — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- [P3] §Ch3. 决策清单 — P-8 的落点写成 `os/libs/minix-boot/src/boot_params.rs:fn normalize_param_buf`，符号段带 `fn ` 前缀，与同表 P-7/P-9 的「路径 + 的 + 符号」写法不一致，锚点无法解析到符号 — 改为 [normalize_param_buf](os/libs/minix-boot/src/boot_params.rs) — 依据: §Ch3. 决策清单

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明；[ARCH] 标签与 fact:fact#F5、fact:pre、body-ch12:§1.1、body-ch12:§1.2、body-ch12:§1.3 逐条核对
- §Ch1. 核心抽象 OK — 对照 §Ch2. 四条不变量、fact:fact#F1、fact:fact#F5、body-ch12:§1.1；三份数据与一条衔接的落点（`BootReport` 九字段、`KernelInfo.authority`、`BootHandoffV1` 固定宽度）与代码一致，校验体只有 `validate_view` 一份
- §Ch2. 四条不变量 OK — 对照 §Ch1. 核心抽象、fact:pre、fact:fact#F2、body-ch12:§1.2；D-I1 的布局守卫与 plain round-trip 测试、D-I2 的 `audit_source_coverage(_for)` 与按类取整、D-I3 的 `fill_*` 提交位、D-I4 的校验时序均在代码中有落点
- §Ch3. 决策清单 OK — 对照 §Ch1. 核心抽象、fact:fact#F5、body-ch12:§1.3；P-1…P-9 的落点符号与常量（`WIRE_MEMMAP_CAP=128`、`WIRE_RESERVED_CAP=256`、72 B 记录、32 B `KinfoStruct`）逐一核对一致
- §Ch4. 衔接声明 OK — 对照 fact:pre、fact:fact#F3、body-ch12:§1.3、body-ch12:§2.3；`pre_init` 与 `head.S` 的 01/02 分界、UEFI 的 `pair_and_classify`→`cross_validate_config_dtb`→`enter_kernel_image_v1` 链、U-Boot 的 `audit_source_coverage` 与 `run_self_boot` 的条件臂均可在 os/ 解析

## Probes
- CE-01: PASS — evidence: 表：failures=[]；freeze_failures=[]；warnings=CE-02,CE-05,CE-06,CE-08（代码集 9 个 os/**/*.rs 文件）
- 删法: §Ch1/§Ch3 两处候选之外的整块减法逐项核对：`FileLoader` 有 UEFI 与 U-Boot 两个生产实现、两处生产调用，删去会把整条装载流程复制两份；`BootReport` 与 `KernelInfo` 分离保住「发送侧尚未宣称 RAM 权威」，删去任一侧都会让九字段与权威分离或凭空多一份权威；`BootHandoffV1` 删去则跨镜像只能传指针，违反 D-I1。未发现「整块删掉后语义覆盖不减」的其它项。
- 可删句: 无——未发现语义覆盖不减的整块删除点；两处记录级项见 Findings。
- 减法对账: 新增 trait/newtype/间接层与 Ch3 决策行对账：`FileLoader`、`BootStorage`、`BootReport`、`KernelInfo`、`BootHandoffV1`、来源记录模型、`RamAuthority` 均有 P-1…P-9 的裁决行；按派发提示跳过 3 条作者豁免，未重报；未发现占位行或漏记。
- 教学概念账: 来源记录、RAM 权威、提交前缀、wire arena、验证票均能在既有概念（`kinfo_t` 字段、来源/投影、暂存—最终窗口）或 P-2/P-4 的裁决下解释，未发现必须让读者另背一套词汇的项。
- 范围疑问: `KernelInfo::kern_stack_top()` 与 `os/kernel/src/lib.rs` 的 `boot_validate_and_prepare` 各算一次 `kern_virt_base + kern_size`（后者不在本篇符号表），两处公式一致；若后续篇目收拢，可删掉一处派生。
- 回读: 设计 §Ch1–§Ch4 与 9 个代码集文件逐条对读；`prepare_and_enter_kernel_image`、`pair_and_classify`、`cross_validate_config_dtb`、`assert_bootstrap_outside_memmap`、`audit_source_coverage` 均在 os/ 有落点。
- 覆盖: 必读 20 项全读；判定范围按 `01-code-scope.txt` 的 2 度符号表，未越界判后续篇目。

SUBAGENT WORK END
