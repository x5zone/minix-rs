<!-- wf5 {"body_sha": "f0b0f2722bce23823e711fe79d5333c33001bcb2e1b123c3af54af6f16d4c2c9", "commit": "b5aad1521884d44f71805c6075b834018b67abfc", "dispatch": "ses_wf502highecode31designb692c9518087", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r31-80ef5be4/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r31-80ef5be4/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r31", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
删法: §Ch4. 衔接声明 / os/kernel-image/src/bootface_common.rs:NAME_POOL 的 const 校验块 → 删掉它并把截断断言移进 name_slot；同轮核过 HigherHalf（3 架构实现 + mock）、HugePages（x86_64/arm64/riscv64/mock/sim）、BootAlloc（init 只委托 resume，region/next/used_bytes/alloc 在 os/ 都有调用点）、BootWindows（EMPTY_PHYS_RANGE 哨兵不出 as_slice）、SelfBootParams/PlacementPool/ModuleCandidate（防字段互换，有真实调用点），没有别的可整块删除项。

- [P3] §Ch4. 衔接声明 — bootface_common::NAME_POOL 的 const 校验块从同一 MODULE_NAMES 生成后又逐字节对回，属镜像断言，只额外封住 name_slot 的截断与 NUL 终止 → 删掉该块，改在 name_slot 内 assert!(bytes.len() < NAME_SLOT)：NUL 终止由 [0u8; NAME_SLOT] 初值加 i + 1 < NAME_SLOT 的写入上界结构性保证，顺序由 build_name_pool 逐项取值保证，语义覆盖不减 — 最小修法：删除 const _ 校验块并在 name_slot 增加长度断言 — 依据: §Ch4. 衔接声明

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明 与 fact:fact#F1、fact:fact#F4：J1–J4 四条不变量在代码中逐条可核，M-1..M-11 的当前落点全部存在，未发现需整块删除的契约。
- §Ch1. 核心抽象 OK — 对照 §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）、body-ch12:§1.1：四时刻模型只作索引，J1–J4 的权威表在 Ch2 统一定义，本章不重复按时刻切分的表，无删改。
- §Ch2. 四条不变量 OK — 对照 fact:fact#F1、fact:fact#F3、body-ch12:§2.4、body-ch12:§2.5：J1/J2 的静态布局判据与 J3/J4 的运行期判据均与 C 源和 Rust 代码一致，CheckedWindows 已删与 DEVICE 注入测试两处说明均与代码相符。
- §Ch3. 决策清单 OK — 对照 fact:fact#F2、fact:fact#F4、body-ch12:§2.2A 两段式布局：unpaged 段与高半段：M-1..M-11 的档位、C 锚点、备选否决与当前落点均可核，未发现应整块删除的决策或缺失的 [ARCH] 标注。
- §Ch4. 衔接声明 OK — 对照 §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）、body-ch12:§2.8：01/02 分工、pre_init 与 head.S 两跳归属、L0–L10 权威清单与 check-layout 的 CI 腿、module_gate 无 slot 等声明均与代码一致；NAME_POOL 的 P3 见 Findings，位置不变。

## Probes
- CE-01: PASS — evidence: 表：代码集 12 个 os/**/*.rs；failures=[]；warnings=CE-02/CE-05/CE-06/CE-08；freeze_failures=[]
- CE-03: PASS — evidence: 表：failures=[]，CE-03 不在 warnings（CE-02/CE-05/CE-06/CE-08）
- CE-04: PASS — evidence: 表：failures=[]，CE-04 不在 warnings；代码集内 rg 无 Rc/RefCell
- 三处一致: M-11 的 [ARCH] 在 §Ch2 与 os/kernel/src/lib.rs 的 Step 1 注释同文同义；正文 Ch2 只有散文对照并指向未写的 §4.3，标签待 Ch4 落笔时对账，本轮不作 finding。
- 教学概念账: 本篇新概念（四时刻、J1–J4、两段式布局、两套命名机制、两个栈顶）在 body-ch12 §1/§2 均有定义、用途与失败推演；代码侧新抽象均有 ≥2 实现或真实调用点。
- 减法棘轮: 本轮没有 SUBTRACTION-TABLE，也没有 diff，无法按「表行数 = 新增数」机械对账；按当前代码集逐项核必要性，结果见 Findings 的删法探针与唯一 P3。
- 回读: J2 的 L7 栈顶（kernel_boot_stack_top == __bss_end）与 M-4 派生的 kern_stack_top（= __image_end）是两个地址，后者含 2 MiB 对齐填充；kernel_info.rs 的访问器注释已明说，不矛盾。

SUBAGENT WORK END
