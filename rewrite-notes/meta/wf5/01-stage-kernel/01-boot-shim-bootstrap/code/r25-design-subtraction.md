<!-- wf5 {"body_sha": "fa37d860c7cba05888c3a6e36a3a0ca954f4530a1f71eb097c04fb6d87fe14d5", "commit": "7933d8c6151fb7d53d486663ae9201223b84a502", "dispatch": "ses_wf501bootcode25design017e282505e7", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r25-0a295ed5/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r25-0a295ed5/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r25", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — D-I4 明确写着 `ValidationLevel::Standard`（`KernelInfo::validate`）没有生产消费者，但 `os/libs/minix-boot/src/kernel_info.rs` 里 `Standard` 变体的文档仍称其为「Production gate」，读者会据此以为它是生产门。 — 最小修法：把该行注释改为「宽松门：与生产门同样要求 boot modules 非空，但不做来源审计；仅宿主测试使用」。
- [P3] §Ch3. 决策清单 — `os/boot-shim/src/loader.rs` 的 `FileBytes<'a>` 只有 `Borrowed(&'a [u8])` / `Owned(Vec<u8>)` 两态，与 `alloc::borrow::Cow<'a, [u8]>` 同形，`as_slice` / `into_owned` 也分别就是 `Cow::as_ref` / `Cow::into_owned`，属可整块删除的自造类型（P-6 只承诺共用 `FileLoader`，没有承诺自造字节所有权枚举）。 — 最小修法：删 `FileBytes`，`FileLoader::read` 返回 `Option<Cow<'a, [u8]>>`；UEFI 侧写 `Cow::Owned`、U-Boot 侧写 `Cow::Borrowed`，所有权两态与零拷贝语义不变。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F5, body-ch12:§1.2
- §Ch1. 核心抽象 OK — fact:fact#F1, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OK — fact:fact#F2, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OK — fact:fact#F3, fact:fact#F5, body-ch12:§2.2
- §Ch4. 衔接声明 OK — fact:fact#F3, body-ch12:§1.3
- §Ch4. 衔接声明 RESOLVED — F-06e08d039e3c — "U-Boot shim 通路无 EBS"

## Probes
- 删法: §Ch3/P-6 loader.rs 的 FileBytes → Cow<'a, [u8]>（UEFI 侧 Owned、U-Boot 侧 Borrowed，零拷贝与所有权两态不变）。
- 减法棘轮: 设计契约没有 SUBTRACTION-TABLE（该表属 design-review 报告，不在本单元输入）；按 P-1..P-8 逐项核对新增抽象，未发现占位行或漏记。
- CE 机械层: failures 为空；warnings 为 CE-02/CE-05/CE-06/CE-08（AI 判定），CE-01/CE-03/CE-04 无失败；本角色只对 CE-06 有独立判定权，见 Findings 与上一行。
- 未读懂处: 无；必读清单全部读到尾，含 main.c、pre_init.c 与 9 个 Rust 代码文件的完整覆盖。
- 可删句: memmap_source.rs 的 collect_arrays 里 sources 数组字面量可用 [EMPTY_SOURCE_RECORD; DTB_SOURCE_MAX] 代替（未提交前缀不被读）；boot_storage.rs 的 ZERO_RECORD 只是 EMPTY_SOURCE_RECORD 的别名。
- 回读: 已复核 D-I4 的 kmain / arch_boot_resume_v1 调用顺序（validate < postconditions < resume_boot_pt_alloc < resume_after_v1_decode）与 Ch4 的 UEFI / U-Boot 落点。
- 结构判定: 五个位置都有实质内容，无空节；Ch1–Ch4 与 fact、body-ch12 无矛盾。

SUBAGENT WORK END
