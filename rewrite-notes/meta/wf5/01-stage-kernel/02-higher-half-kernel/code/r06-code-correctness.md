<!-- wf5 {"body_sha": "bbe543c6e2e961d1bbd56b5a59fa55ce8f2856c375874ceea22b9d811d602dea", "commit": "a93fd8ffa330d778ec69ba12086c269aadd645d8", "dispatch": "ses_wf502highecode06codecf32575d3d595", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "os/qemu-tests/run_all.sh": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r06-cc6e3158/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r06-cc6e3158/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r06", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch3. 决策清单 — M-11 的理由写「32 位 C 在内核运行的 4 GiB 窗口内必须全铺」，与正文 §2.4 的「不要把省事当成必须……全铺是达成它的廉价手段，不是它本身的要求」矛盾，把 [ARCH] 偏离的理由说重了。 — 最小修法：改成「32 位 C 在 4 GiB 地址空间内全铺（廉价手段，并非硬性要求）；64 位 Rust 用最小窗口即可，未登记空洞保持 PRESENT 会掩盖野访问」。 — 依据: body-ch12:§2.4
- [P3] §Ch2. 四条不变量 — J2 写「跨距 2 MiB 对齐」而未限定范围：C 侧 `pg_mapkernel` 按 4MB 大页向上取整映射，`_kern_size` 本身不要求 2 MiB 对齐（正文 §1.2 与 §2.4 同此口径），2 MiB 收口只是 Rust 生产镜像 `.ld` 的契约。 — 最小修法：行内加「Rust 生产镜像」限定，或补一句 C 侧按 4MB 大页取整。 — 依据: body-ch12:§1.2, body-ch12:§2.4
- [P3] §Ch4. 衔接声明 — 「循环下标只用于 `NAME_POOL[i]`/`entries[i]`」与代码不符：`place_modules` 里 `i` 还用于 `module_table[i]` 与名字池地址 `pool.names + i*NAME_SLOT`。 — 最小修法：改为「循环下标只用于 `NAME_POOL[i]`/`entries[i]`/`module_table[i]` 与名字池偏移」。 — 依据: §Ch4. 衔接声明

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 依据: fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §Ch1. 核心抽象 OK — 依据: §02-design.v4, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 依据: body-ch12:§1.2, body-ch12:§2.4, fact:fact#F1, fact:fact#F3
- §Ch3. 决策清单 OPEN — 依据: body-ch12:§2.4
- §Ch4. 衔接声明 OK — 依据: body-ch12:§1.3, body-ch12:§2.2A, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 RESOLVED — F-02229b926e19 — "输入字节无对齐保证，错误变体可测"

## Probes
- 反例: §Ch2.J2 — C 侧 `_kern_size` 不保证 2 MiB 对齐，`pg_mapkernel` 以 4MB 大页步进；「跨距 2 MiB 对齐」只在 Rust 生产镜像由 `.ld` 的 `ALIGN(0x200000)` 与 ASSERT 成立。
- CE-01: PASS — evidence: 表：failures 为空（代码集 11 个 os/**/*.rs 文件；warnings: CE-02、CE-05、CE-06、CE-08）
- 回读: os/libs/minix-elf/src/lib.rs 的 `SegmentIter::new`、`next` 已用 `checked_mul`/`checked_add`，`parse_phdr` 用 `checked_add` 与 `image.get(offset..)`，并有 `test_segment_iter_phdr_offset_overflow_is_rejected` 回归测试；F-02229b926e19 的代码面已修复。
- 未读懂处: 无（必读集已 100% 读完：规则四份、设计、fact、body-ch12、18 个代码文件）。
- 可删句: 无。
- 结构判定: Ch1 只作索引、Ch2 承担 J1–J4 与 [ARCH] 口径、Ch3 决策表、Ch4 边界声明，四章无重复。

SUBAGENT WORK END
