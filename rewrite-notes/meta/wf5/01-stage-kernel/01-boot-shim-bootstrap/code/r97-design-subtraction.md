<!-- wf5 {"body_sha": "433eea0aa4dd6fb225ea357f54e40c2da49a76d776f8ac2f688de8aa58391d02", "commit": "a66c3a4752c08d4b7b81b6cdfcc181ef7d814fbd", "dispatch": "ses_wf501bootcode97design4ad7b5ead2bf", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r97-45611748/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r97-45611748/inputs/body-ch12-ffb20015.md": 1.0}, "role": "design-subtraction", "round": "r97", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "ffb2001595ae187ca42afe35be4ef8b3af6038989db57bf5134cdb2295a31f3c", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch3. 决策清单 — P-6-B 的「`from_tag(1)` 解码为已知域后由来源门拒绝」对 `SourceKind::UefiExcluded` 不成立：[UefiExcluded](os/libs/minix-boot/src/handoff_v1.rs) 在 Virtual 域仍可解码（仅供 provenance，覆盖审计忽略），被来源门拒绝的只是普通 kind — 在 P-6-B 补「普通记录被拒，`UefiExcluded` 例外」 — 依据: §Ch2. 四条不变量

删法: §Ch2 D-I4 的两级门可收成一个 `validate_view(&BootReport, Option<RamAuthority>)` 入口，删掉 `BootReport::validate_before_tables` 与 `KernelInfo::validate_requiring_sources` 两个薄方法后语义覆盖不减；已核全仓调用点（bootface_common.rs、lib.rs、handoff_v1_read.rs、kernel_info.rs 及宿主夹具），两级方法名承载「未声明/已声明权威」的差异，合并只会把 `Option` 传到每个调用点，故保留。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch3. 决策清单; 对照 fact:fact#F5, body-ch12:§1.3
- §Ch1. 核心抽象 OK — 依据: §Ch1. 核心抽象, §Ch3. 决策清单; 对照 fact:fact#F1, fact:fact#F5, body-ch12:§1.3
- §Ch2. 四条不变量 OK — 依据: §Ch2. 四条不变量, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）; 对照 fact:fact#F2
- §Ch3. 决策清单 OK — 依据: §Ch3. 决策清单, §Ch1. 核心抽象; 对照 fact:fact#F3, fact:fact#F4（P-6-B 的 P3 见 Findings，不阻断）
- §Ch4. 衔接声明 OK — 依据: §Ch4. 衔接声明, §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）; 对照 fact:pre

## Probes
- CE-01: PASS — evidence: 表：CE 机械层 failures=[]（引擎开轮表；warnings CE-02/05/06/08 非 FAIL）
- 减法棘轮: 设计没有 `## SUBTRACTION-TABLE` 小节；按 Ch3 的 P-1..P-9 + P-6-A/P-6-B 逐项对账本次判定范围内的新增抽象（FileLoader/FileBytes、BootStorage/BootReport、BootHandoffV1/WireSourceRecord、RamAuthority、SourceRecord/SourceRange/SourceKind/SourceOrigin/InputObjectId/AddressDomain、KernelInfo、KinfoStruct、ParamStats），均能在决策表找到落点，未发现占位行或漏记。
- 结构判定: Ch1 的「三份数据 + 一条衔接」与代码的三类载体（BootStorage/BootReport、BootHandoffV1、KernelInfo）一一对应；`KernelInfo` 只多一个构造期绑定的 `authority`，删掉它会把权威与投影重新拆成两个自由参数（正是 D-I2 要封的配对错误），判为最小形态。
- 未读懂处: P-8 的「十条可观察分歧见正文 §3.2.2」在本 code 单元无法核对（正文 Ch3 尚未写）；按设计前向引用处理，不判 finding。
- 范围疑问: 直核面的 `place_modules` 与文件面的 `load_boot_modules_into` 是两套模块落页实现（前者不在判定范围）；P-6 只承诺取件面按路径收敛、载荷形状同一，未承诺共享落页循环，暂记不判。
- 回读: 已复核三条作者豁免（RamAuthority 薄 newtype、FileBytes 与 Cow 同构、AddressDomain::Virtual 无生产者）在新设计文本 P-2/P-6-A/P-6-B 与代码中的落点，未重报。

SUBAGENT WORK END
