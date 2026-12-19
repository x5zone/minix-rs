<!-- wf5 {"body_sha": "8913532a4ff6e950f7d26d9b85a4ad3477d72d464c3da0ef4bbf4cc2e5f3a06d", "commit": "1533131e0c749b9a8ba0fccd767f9c9661d7384a", "dispatch": "ses_wf502highecode07codecb6cf3693ed01", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "os/qemu-tests/run_all.sh": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r07-12cfb18b/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r07-12cfb18b/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r07", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch2. 四条不变量 — 设计第 19 行称标注口径含两处代码且英文标记已改为 “minimal boot identity windows / supervisor-only flags”，但 `os/arch/src/lib.rs` 的 `BOOT_IDENTITY_MAP_END` 处仍是中文旧标记 `// [ARCH: boot 最小恒等窗口；跨镜像通路不再铺低 4 GiB]`，既非英文也未含 supervisor-only，设计对自身代码标注状态的事实断言与源码锚点不符 — 最小修法：把 `os/arch/src/lib.rs` 该标记改为英文 `[ARCH: minimal boot identity windows / supervisor-only flags]`（与 `os/kernel/src/lib.rs` 的 Step 1–3 注释对齐），或把设计段收窄为只声明 `os/kernel/src/lib.rs` 一处已改 — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§2.4
反例: os/arch/src/lib.rs:221 的 `BOOT_IDENTITY_MAP_END` 标注仍是中文旧文本，与设计第 19 行“英文标记改为 minimal boot identity windows / supervisor-only flags”直接对不上；已核对同设计所指另一处 os/kernel/src/lib.rs:1034 的英文标记存在。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 fact:fact#F1, fact:fact#F3, body-ch12:§1.1
- §Ch1. 核心抽象 OK — 对照 fact:fact#F1, body-ch12:§1.1, body-ch12:§2.0
- §Ch2. 四条不变量 OPEN — 依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, body-ch12:§2.4
- §Ch3. 决策清单 RESOLVED — F-92c79f5e8f3c — "32 位 C 在 4 GiB 地址空间内全铺（廉价手段，非硬性要求）"
- §Ch4. 衔接声明 OK — 对照 body-ch12:§1.3, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：代码集 11 个 os/**/*.rs 文件；failures=[]；warnings=[CE-02, CE-05, CE-06, CE-08]
- 已核范围: 设计全文 51 行、fact 全文、body-ch12 全文、必读代码 18 个文件全文；并对照 minix3 i386/kernel.lds、pg_utils.c、mpx.S 与 os/boot-shim 相关锚点。
- 可删句: 无
- 未读懂处: 无
SUBAGENT WORK END
