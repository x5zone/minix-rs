<!-- wf5 {"body_sha": "42277327e3c57b8127c9bae2ab389bdb0b8bda36b43be71b17b490f2c49a7174", "commit": "2a26e4bcb8d4701a6c3782be75a8b84dd2ac3c8c", "dispatch": "ses_wf501bootcode09testa689448073f5c", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kerninfo.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/test-audit.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r09-48a96a5c/inputs/body-ch12-0839851b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r09-48a96a5c/test-audit.prompt.md": 1.0}, "role": "test-audit", "round": "r09", "rules": "e290b256b35f9b3c", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §Ch2. 四条不变量 — 变异存活：把 [source_records](os/libs/minix-boot/src/boot_storage.rs) 的 `unwrap_or(0)` 改成 `unwrap_or(DTB_SOURCE_CAP)` 后，空 storage 的 `report()` 暴露 40 条未提交的 `EMPTY_SOURCE_RECORD`，而 `cargo test -p minix-boot -p boot-shim --lib` 仍 exit 0（353 passed）；D-I3「report() 只暴露已提交前缀」的 source 族没有 fresh-storage 空断言守护，`validate_requiring_sources` 的「空分区即生产者回归」fail-stop 也随之被非空切片绕过 — 在 `a_fresh_storage_reports_empty_lists_and_zero_param_bytes` 增加 `source_records` 为空的断言（并补一条未 fill 的 report 走 strict 门的反例） — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- [P2] §Ch3. 决策清单 — 失败路径零覆盖：[place_modules](os/kernel-image/src/bootface_common.rs) 的 basename 不匹配、`len == 0`、源区间逃出 memmap、源与 bump 池重叠、目的页压内核镜像、bump 池耗尽六条拒绝臂没有任何测试抵达；该函数在 `kernel-image` bin（`test = false`）里，qemu 脚本只 grep `module placement failed`（对应表项不足一条），其余串口串无脚本断言 — 把 `place_modules` 的判据移入 `kernel_image_gates` lib 目标并加构造 `BootFileTable` 的宿主测试，或为每臂加一条 grep 串的真机负例 — 依据: §Ch3. 决策清单, fact:fact#F3
- [P3] §Ch3. 决策清单 — 测试冗余：[test_compute_kernel_layout_from_mock_elf](os/boot-shim/src/loader.rs) 上方连续两行 `#[test]`，同一测试注册两次（`cargo test -p boot-shim --lib -- --list` 同名两行，`-- --exact` 显示 `running 2 tests`），测试计数虚增且两行属性无差异 — 删掉重复的 `#[test]` 一行 — 依据: §Ch3. 决策清单, fact:fact#F1
- [P3] §Ch3. 决策清单 — 无效空转：[source_destination_overlap_stops_before_any_segment_write](os/boot-shim/src/loader.rs) 的 `assert_eq!(elf, before)` 不可能失败——闭包只调 `compute_kernel_layout(...).validate()`，从不进入 `load_segments_into_phys_memory`，注释所称「byte-for-byte 证明先校验后写」不成立；把 `load_kernel_with_loader_gated` 改成先复制后 validate 该测试仍绿 — 删除该恒真断言与对应注释，或改为经 `load_kernel_with_loader_gated` 走加载路径后断言目的缓冲区未变 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F4, body-ch12:§1.1
- §Ch1. 核心抽象 OK — 依据: fact:fact#F5, body-ch12:§1.2, body-ch12:§2.2
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量, fact:fact#F5, body-ch12:§1.2
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, fact:fact#F3, body-ch12:§2.2
- §Ch4. 衔接声明 OK — 依据: fact:fact#F4, body-ch12:§1.3, body-ch12:§2.1

## Probes
- CE-01: PASS — evidence: 表：代码集 10 个 os/**/*.rs，failures 空，freeze_failures 空（warnings: CE-02/CE-05/CE-06/CE-08）
- 变异: §Ch2 — BootStorage 的 source_records 未提交前缀缺少 fresh-empty 断言，把 `unwrap_or(0)` 改成 `unwrap_or(DTB_SOURCE_CAP)` 后全绿（存活）。
- 变异演练: [source_records](os/libs/minix-boot/src/boot_storage.rs) 把未提交前缀的 `unwrap_or(0)` 改成 `unwrap_or(DTB_SOURCE_CAP)` → cargo test -p minix-boot -p boot-shim --lib → exit 0（存活，353 passed）
- 变异演练（对照，红）: [fill_modules](os/libs/minix-boot/src/boot_storage.rs) 删掉二次 fill 的 assert → cargo test -p minix-boot fill_modules_twice_is_refused → exit 101（红，test did not panic as expected）
- 变异演练（对照，红）: [audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs) 把 authority 过滤改成恒真 → cargo test -p minix-boot uefi_projection_cannot_be_covered_by_a_dtb_memory_record → exit 101（红）
- 命令与目标: 全部实验在 audit/os 副本上跑，TMPDIR 与 CARGO_TARGET_DIR 均钉在 tmp/workflow-v5/runs/.../audit/ 下；三个变异均已还原，`diff -q` 对源文件确认字节一致。
- 基线: cargo test -p minix-boot（218 passed）、-p boot-shim --lib（135 passed）、-p minix-kernel --features mock（全绿）。
- 双向对账: 设计 D-I1 的布局守卫与 round-trip 测试、D-I2 的两个 audit、D-I3 的四族二次 fill panic、D-I4 的 source-order pin（os/kernel/tests/store_before_alloc_pin.rs 覆盖 run_self_boot 与 kmain 的顺序）均在代码里存在且断言有效，无虚构测试名。
- 未读懂处: `place_modules` 直接把 `NAME_POOL` 字节写进物理名字池而不复用 `BootStorage.modules` 的名字槽，属设计选择，未按缺陷计。
- 结构判定: 设计五节的落点符号（KernelInfo/BootReport/BootHandoffV1、ram_authority、BootStorage 的 fill_* 与 report、validate_* 调用序）与代码一一对应；OPEN 只来自上列测试缺口。
- 可删句: loader.rs 中 `source_destination_overlap_stops_before_any_segment_write` 的 `elf == before` 断言与「byte-for-byte」注释（见 [P3]）。

SUBAGENT WORK END
