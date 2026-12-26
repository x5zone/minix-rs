<!-- wf5 {"body_sha": "cb9739fbb81762b85be3171d33b364c5412f68d5bc2e75e08dcce329f57922d9", "commit": "1ab5b7a8a8f61a6c12860b95301256303b9238b2", "dispatch": "ses_wf502highebodych323design1f70c34c2409", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r23-56451b34/artifact/body-ch34-7e8e3d49.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r23-56451b34/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r23", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch34", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "983db3a2d921b9e33f99b2179bec6b7a011f5fa935718d9e0e2b4c5f7cac3f01"}} -->
## Findings
- [P2] §3.5 — 取舍表把「不收口，运行时按实际 `kern_size` 用 4KiB 细粒度建表」的否决理由只写成建表页数与池容量成本，没有落到设计 M-6/J2 的契约否决（不收口直接违反 Rust 生产镜像跨距 2 MiB 对齐，L5/L9 必红；且 `plan_kernel_mapping` 只选大页粒度），读者会把它读成成本偏好而不是契约否决。 — 最小修法：在该行否决理由补「不收口违反 J2/L5/L9（生产镜像跨距须 2 MiB 对齐），且当前策略层只选大页粒度；4 KiB 页表页数只是附加代价」，或按设计 M-6 的否决口径重写。 — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单, outline-ch34:§3.5
- [P3] §3.4 — 「`Paging` 本身已有 19 个成员（`const PAGE_SIZE` 与 18 个方法）」与冻结源码不符：`os/arch/src/arch/paging.rs` 的 `trait Paging` 现为 1 个关联常量加 22 个方法（共 23 个成员）。 — 最小修法：改为「23 个成员（`const PAGE_SIZE` 与 22 个方法）」，或删去精确计数。 — 依据: code:§Ch1. 核心抽象
- [P3] §4.4 — 正文把 riscv64 的 `checked_sub`/`expect` 写成「`kern_virt_base >= kern_phys_base` 不成立时在启动期报错」的前提检查，但设计记录 `check_boot_postconditions` 已在更早拒绝 `kern_virt_base <= kern_phys_base`（要求严格大于），此处只是静态守卫，两处口径不一致。 — 最小修法：补一句「更早由 `check_boot_postconditions` 拒绝 `<=`（要求严格大于），此处的 `checked_sub`/`expect` 只是静态守卫」。 — 依据: code:§Ch2. 四条不变量

## Verdicts
- §3 OK — 对照 code:§Ch1. 核心抽象、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.0 OK — 对照 §3.0、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.1 OK — 对照 outline-ch34:§3.1、code:§Ch3. 决策清单
- §3.2 OK — 对照 outline-ch34:§3.2、code:§Ch3. 决策清单
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch3. 决策清单
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OPEN — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单, outline-ch34:§3.5
- §3.6 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.7 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch3. 决策清单
- §失败现场： OK — 对照 outline-ch34:§3.1、code:§Ch3. 决策清单
- §小结 OK — 对照 outline-ch34:§构件声明、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §术语 OK — 对照 outline-ch34:§构件声明
- §4 OK — 对照 code:§Ch4. 衔接声明、outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.1 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、code:§Ch3. 决策清单
- §4.2 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、code:§Ch3. 决策清单
- §4.3 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量
- §4.4 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch3. 决策清单
- §4.5 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、code:§Ch4. 衔接声明
- §4.6 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4
- §小结 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明
- §术语 OK — 对照 outline-ch34:§构件声明

## Probes
- 未读懂处: §4.5.1 把「两个收敛点」「四种入口/执行形态」「架构 × 链五行」和两个计数限定的括注放进同一段，读一遍难以复原四种形态与五条通路/五行的换算，需要回看 §4.5 与 §3.1 表。
- 可删句: §4.5.1 的「x86 的完整 stub 就是上面这一段」在本节没有对应代码块可指，读起来像残句；可删或改指符号 `__minix_x86_enter_image`。
- 回读: §3.5「把收口语句删掉会怎样」先给运行期 `plan_kernel_mapping` panic 的现场，随后才说第一道门是链接期 ASSERT 直接失败，需要回头确认前提是「连 ASSERT 一起删」。
- 结构判定: Ch3 按 §3.1–§3.8 逐节回收、Ch4 按 §4.1–§4.6 实现顺序展开，与大纲 §N.M 骨架一致；设计的三枚 `[ARCH]` 标签在正文 §3.2/§3.6/§4.3 与代码 `lib.rs`/`paging.rs`/`minix-elf` 三处对得上。
- 语料核对: `paging.rs` 的 `trait Paging` 当前是 23 个成员（1 const + 22 方法），正文 §3.4 的「19 个成员」已过期；`os/kernel-image/*.ld` 的基址、ASSERT、`KERN_SIZE` 与 §3.1/§3.5/§4.1 的叙述一致。
- 取舍表核对: §3.5 第 2 行的 4KiB 备选只给了建表页成本，没有引 J2/L5/L9；其余取舍行（M-1/M-2/M-3/M-4/M-5/M-8/M-11）与设计 decision 表的方向一致。

SUBAGENT WORK END
