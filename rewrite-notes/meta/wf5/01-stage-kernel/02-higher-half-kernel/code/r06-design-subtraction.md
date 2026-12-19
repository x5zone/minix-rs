<!-- wf5 {"body_sha": "4a004a625955757d60069b5706e2717e29a9ff881c42882421a14615b16cfb85", "commit": "a93fd8ffa330d778ec69ba12086c269aadd645d8", "dispatch": "ses_wf502highecode06design8b1526ddf3f4", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "os/qemu-tests/run_all.sh": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r06-cc6e3158/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r06-cc6e3158/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r06", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §Ch3. 决策清单 — M-11 只登记了 Step 1 的窗口范围，同一机制里的 PDE 标志偏离仍未入账：C 的 pg_identity 对每项置 I386_VM_USER，并对内存上界以上置 PWT 与 PCD；Rust 的 Step 1 用 supervisor-only 标志，且只对登记的设备窗口置 DEVICE，未登记空洞保持可缓存。最小修法：把 M-11 扩成 Step 1 的完整偏离记录（或在 M-11 后加 M-12）：档位 [ARCH]，C 锚点 [`pg_identity`](minix3/minix/kernel/arch/i386/pg_utils.c)，理由写清 USER 位与缓存属性两侧的划法，以及「未登记空洞在运行期没有访问者」这一没有运行期断言的前提，备选写「继承 C 的 USER 与 PWT/PCD 划法」并给出否决理由；Ch2 的标注段与 Step 1 代码注释同步补同名 [ARCH] 标记，正文侧随 Ch4 的 02 对照落。 — 依据: fact:fact#F3, body-ch12:§2.4
- [P3] §Ch3. 决策清单 — M-1..M-11 的 delta 列全部写「首轮无基线」，但这一节上一轮已经评审过（F-82e25ab2255e 就落在 §Ch3），本轮新增的 M-11 也没有相对上轮的 delta，delta 列等于没有记录变化。最小修法：把「本轮是决策表首轮评审」改成当前轮次，并至少给 M-11 写「新增，回应 F-82e25ab2255e」，其余行写「相对上轮无变化」或各自实际变化。
- [P3] §Ch2. 四条不变量 — J1 与 J2 的判据列只列 L4 与 L5/L7/L9/L10：上一版按时刻的索引表在「摆放」一行还给过 L3c（首段 LMA = 物理基址），合并进 J 表后 L3c 消失，而 L4 以首段自身为基线，不能代替 L3c 的绝对基址断言。最小修法：在 J1 的判据里补 L3c。

## Verdicts
- §02-design.v4 OK — 对照 fact:pre、body-ch12:§1
- §Ch1. 核心抽象 OK — 对照 §Ch2. 四条不变量、body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照 §Ch3. 决策清单、fact:fact#F1、body-ch12:§1.2、body-ch12:§2.4
- §Ch3. 决策清单 RESOLVED — F-82e25ab2255e — "未登记空洞保持 PRESENT 会掩盖野访问，最小窗口把它们变成页错误"
- §Ch3. 决策清单 OPEN — 依据: fact:fact#F3, body-ch12:§2.4
- §Ch4. 衔接声明 OK — 对照 §02-design.v4、body-ch12:§1.3

## Probes
- 删法: 对 §Ch2/§Ch3 与 11 文件代码集（paging_ext.rs、arch/src/lib.rs、kernel-image 五件、boot_alloc.rs、kernel/src/lib.rs、kernel_info.rs、minix-elf/lib.rs）核对新增抽象：HugePages 有 mock/x86_64/arm64/riscv64 四个实现且有跨架构消费者，HigherHalf 有三架构实现，PageSize 与 BootPageSupport 的每个访问器都有 boot_policy 或 boot_dm 的真实读者，boot_alloc 的六个转发函数是单例全局的唯一入口（boot_pt_alloc 还要当函数指针注册），没有可整块删除而语义覆盖不减的 trait 或 newtype。

SUBAGENT WORK END
