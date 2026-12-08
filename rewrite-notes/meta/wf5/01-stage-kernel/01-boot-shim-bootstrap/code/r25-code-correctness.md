<!-- wf5 {"body_sha": "9de73dfd152d28c16be09d3c1f35f278c1d49e24ffa992cc0ed774ce3825bf23", "commit": "7933d8c6151fb7d53d486663ae9201223b84a502", "dispatch": "ses_wf501bootcode25codec80ca2d9d83d5", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r25-0a295ed5/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r25-0a295ed5/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r25", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — `os/libs/minix-boot/src/memmap_source.rs` 的 `DtbMemMapError` 枚举里「Known boundary」注记仍称 `reg` 值在完整元组之后带截断尾时「本层不可见」，与现行实现相反：`reg_value_has_whole_tuples` 在遍历前按 `(#address-cells + #size-cells) * 4` 校验字节长度，`/memory` 与 `/reserved-memory` 都拒绝该形状，且 `dtb_truncated_reg_tail_after_a_complete_tuple_is_rejected` / `dtb_truncated_reserved_reg_tail_after_a_complete_tuple_is_rejected` 正断言拒绝；读者会据此以为边界仍开，可能重开已关闭的缺口。最小修法：把该注记改为「截断尾由遍历前的元组整宽校验拒绝」，或直接删除。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1, §Ch2, fact:fact#F5
- §Ch1. 核心抽象 OK — 依据: §01-design.v4, §Ch2, fact:fact#F3
- §Ch2. 四条不变量 RESOLVED — F-0477e08adec4 — "每个投影字节有来源约束"
- §Ch3. 决策清单 OK — 依据: §01-design.v4, §Ch1, body-ch12:§1.3
- §Ch4. 衔接声明 OK — 依据: §01-design.v4, §Ch2, fact:fact#F3

## Probes
- CE-01: PASS — evidence: 表：failures=[]（CE-01 无失败项；warnings 只列 CE-02/CE-05/CE-06/CE-08）
- 反例: os/libs/minix-boot/src/memmap_source.rs:DtbMemMapError 的 Known-boundary 注记声称完整元组后的截断尾不可见，但 2/2 cells 下 6 字 reg 现在被 reg_value_has_whole_tuples 拒绝为 UnsupportedMemoryReg，注记与实现相反。
- 回读: F-0477e08adec4 的最小修法已落地：reg_value_has_whole_tuples 在 /memory 与 /reserved-memory 遍历前校验元组整宽，两个 trailing-truncated 用例分别断言 UnsupportedMemoryReg 与 UnsupportedReservedDeclaration。
- 核对范围: 必读的 9 个 os Rust 文件与 minix3 的 main.c/pre_init.c 全量读完；设计五节逐条对代码与 C 源核过（4 GiB LIMIT 在 i386/earm 两处 pg_utils.c 均属实，D-I4 的校验顺序在 os/kernel/src/lib.rs 的 756-758 与 1876-1878 属实，RamAuthority 的 0/1 解码在 handoff_v1_read.rs 属实）。

SUBAGENT WORK END
