<!-- wf5 {"body_sha": "0d0816bf565918e7003ba999220bad6bf1de129835558c8f6b869a9377dc309b", "commit": "3a9c9307f90be5f63afdb2a6cbcaa17f09c63645", "dispatch": "ses_wf502highecode54design099bfaab0297", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r54-1223ca71/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r54-1223ca71/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r54", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch3. 决策清单 — M-3 的 ELF 头结构里 `Elf64Ehdr::e_type` 已无生产读者（`parse_ehdr` 在局部校验后仍把它存进结构，唯一读取者是本文件 `test_parse_ehdr_valid` 的镜像断言），与已删除的 `e_machine`/`machine_type` 属同一残留族；同族其余字段 `e_entry`/`e_phoff`/`e_phentsize`/`e_phnum` 均有真实读者 → 删掉 `e_type` 字段，`parse_ehdr` 保留局部 `e_type != ET_EXEC` 校验，拒绝路径已由 `test_parse_ehdr_not_executable` 独立钉住，语义覆盖不减 — 最小修法：删除 `Elf64Ehdr::e_type` 字段与构造处赋值，测试只保留错误变体断言 — 依据: §Ch3. 决策清单, body-ch12:§2.2
- [P3] §Ch4. 衔接声明 — `PreparedJump` 是只服务 `prepare_kernel_image_v1`/`enter_kernel_image_v1` 一对函数的私有记录，文档以「两个裸 u64 会被对调」为由，但字段本身已是 `VirBytes`/`PhysBytes` 两个不可互换的类型，元组同样编译不过 → 返回 `(VirBytes, PhysBytes)` 并在调用处解构，语义覆盖不减（同族已核：`PlacementPool`、`SelfBootParams` 各有多个调用点，`BootWindows` 有多个构造/读取点，均保留） — 最小修法：删 `PreparedJump`，`prepare_kernel_image_v1 -> (VirBytes, PhysBytes)`，`enter_kernel_image_v1` 直接解构这两个值 — 依据: §Ch4. 衔接声明
- [P3] §Ch4. 衔接声明 — `arch_boot_test` 与它唯一调用的 `mock_kmain_ok` 在全仓没有调用者（`os/kernel/tests/store_before_alloc_pin.rs` 只在注释里提到），且 `arch_boot_test` 内 `use minix_arch::paging::mock::MockPaging;` 未使用 → 整块删除，或在需要 mock 启动流测试时直接调 `arch_boot_impl::<MockBootArch>` 并断言返回值，语义覆盖不减 — 最小修法：删两函数与该 import（或补一个真实调用测试） — 依据: §Ch3. 决策清单
- [P3] §Ch4. 衔接声明 — `register_panic_diagnostic` 的文档声明「Called once from bsp_finish_booting」，实际有三处调用（`arch_boot_finish`、`resume_additive`、`bsp_finish_booting`）→ 文档改为列出三处与各自理由（或收敛到必要的一处调用），语义覆盖不减 — 最小修法：改 `register_panic_diagnostic` 的文档说明幂等与三处调用，或删掉重复的一处并同步文档 — 依据: §Ch4. 衔接声明

## Verdicts
- §02-design.v4 OK — 对照 fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §Ch1. 核心抽象 OK — 对照 body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — 对照 fact:fact#F1, fact:fact#F3, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照 fact:fact#F1, fact:fact#F2, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2
- §Ch4. 衔接声明 OK — 对照 body-ch12:§1.3, body-ch12:§2.2A, fact:fact#F3

## Probes
- CE-01: PASS — evidence: 表：failures 为空，代码集 12 个 os/**/*.rs 文件
- CE-03: PASS — evidence: 表：failures 为空（通用层无硬件机制泄漏）
- CE-04: PASS — evidence: 表：failures 为空（执行模型无 Rc/RefCell 跨 CPU）
- 删法: §Ch3 M-3 / os/libs/minix-elf/src/lib.rs:Elf64Ehdr::e_type — 删字段后 parse_ehdr 仍局部校验 ET_EXEC，唯一读者是本文件测试的镜像断言，拒绝路径已有独立负例。
- 减法棘轮: 02-design.v4.md 无独立 ## SUBTRACTION-TABLE（它属 CE-06 的 design-review 报告，不属于设计文档）；按 M-1..M-11 的「备选与否决」列逐条对账：本轮代码集里的新增抽象 HugePages、PageSize、PageSupport、BootPageSupport、BootWindows、HigherHalf、BootAlloc、PlacementPool、SelfBootParams、PreparedJump、ModuleCandidate/ModuleReject、SegmentIter/LoadSegment，除 PreparedJump（已报）外均有 ≥2 个实现/调用点或封住可命名非法态；M-2 的合模板、M-5 的并 trait、M-8 的去 trait 三个减法方向都已有具体否决理由。
- 教学概念账: 本设计是 meta 中间产物，不面向读者；读者可见的新概念（四时刻、J1–J4、两段式布局）在 body-ch12 记账，本轮设计没有新增读者可见概念。
- ARCH 三处: M-11 的两条 [ARCH]（最小恒等窗口、Step 1 supervisor-only）在 02-design.v4 §Ch2 与 os/kernel/src/lib.rs 的注释里口径一致；读者侧两处在 body-ch12 §Ch4，本单元未输入，无法在轮内核对。
- 未读懂处: 无（全部必读文件已通读；qemu 回归范围见 rewrite-notes/meta/design/01-stage-kernel/02-qemu-scope.txt）。

SUBAGENT WORK END
