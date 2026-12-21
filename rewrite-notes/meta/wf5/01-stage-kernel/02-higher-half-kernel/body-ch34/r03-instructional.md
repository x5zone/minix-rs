<!-- wf5 {"body_sha": "bdd036b3c1c18fd63126c32109396cba83eb7b4d98fbbe620c322dbd87af03e6", "commit": "af038a70a19f77f9967427c0ef09d4778e0e27e5", "dispatch": "ses_wf502highebodych303instru46ad2ac6e6a5", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r03-4e73f062/artifact/body-ch34-2fee8dd7.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r03-4e73f062/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r03", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "df744ef5ad3eed17d13eb2edfb86a4a16939ec2f1c3871287a61d73c6ad045a6"}} -->
## Findings

- [P2] §3.1 — 「生产交接形态（v1 handoff）」一段近七百字里同时铺开三类通路、六块载荷、多种视图和 `delta`/`ldr`/`direct leg` 等尚未定义的名字，而紧随其后的表已经承担同一分类，读者在第一节就要记住整套术语。最小修法：该段压成每类通路一句（v1 交接 / 直核自引导 / 测试载体），细节交给下表与 §3.7/§4.4。依据: outline-ch34:§3.1
- [P3] §3.2 — 「`SegmentIter::new` 还做整表边界检查」的锚点写成 `fn next`，但整表边界检查在 `SegmentIter::new`，`next` 只做逐项 checked 运算。最小修法：把锚点改为 `fn new`（必要时另给 `fn next`）。依据: outline-ch34:§3.2
- [P3] §3.3 — 正文写 `KernelInfo.kern_virt_base`/`KernelInfo.kern_size`，这两个字段实际在 `KernelInfo.report`（§4.4 代码即 `kinfo.report.kern_virt_base`），§3.1 表头的「KernelInfo 字段」也是同一简写。最小修法：改为 `KernelInfo.report.kern_*`，或在首次出现处说明经 `report` 暴露。依据: outline-ch34:§3.3
- [P3] §3.6 — 「Rust 侧的反序后果见 §4.3」里的「先映射高半再开分页」在 §4.3 没有落点（§4.3 只推演恒等窗口缺覆盖与 Step 2 守卫）。最小修法：在 §3.6 就地补一句反序后果，或把指针限定到后半句。依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- [P3] §4.3 — 代码用 `layout.virtual_base`/`physical_base`/`size`，这是 `boot_policy.rs` 的 `KernelLayout`，名字从未在正文出现；§4.2 的 `layout` 却是另一个类型 `KernelLoadResult`（字段为 `kern_virt_base` 等），读者无法把两处对上。最小修法：在 §4.3 代码前加一句类型与字段映射（`KernelLayout` 三字段 ↔ `kern_virt_base`/`kern_phys_base`/`kern_size`，且与 `KernelLoadResult` 不同型）。依据: outline-ch34:§4.3/4.4 建根与成对跳转

## Verdicts

- §3 OK — 对照: outline-ch34:§Ch3 大纲（Rust 设计决策）、code:§Ch3. 决策清单
- §3.0 OK — 对照: outline-ch34:§本质 / 大纲原则、outline-ch34:§构件声明
- §3.1 OPEN — 依据: outline-ch34:§3.1
- §3.3 OK — 对照: outline-ch34:§3.3、fact:fact#F1
- §3.4 OK — 对照: outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 对照: outline-ch34:§3.5、code:§Ch2. 四条不变量
- §3.6 OK — 对照: outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.7 OK — 对照: outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch4. 衔接声明
- §3.8 OK — 对照: outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch4. 衔接声明
- §失败现场： OK — 对照: outline-ch34:§Ch3 大纲（Rust 设计决策）、fact:fact#F4
- §4 OK — 对照: outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明
- §4.0 OK — 对照: outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — 对照: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F1
- §4.2 OK — 对照: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4
- §4.4 OK — 对照: outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch4. 衔接声明
- §4.5 OK — 对照: outline-ch34:§4.5/4.6 完整路径与 C 对照、code:§Ch1. 核心抽象
- §4.6 OK — 对照: outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F3
- §3.2 RESOLVED — F-2e42bc00de13 — "解析器接口零堆分配（返回迭代器）；调用方按需收集段表（boot-shim 收进 `Vec`）"
- §4.3 RESOLVED — F-edd4efa78c8b — "riscv64 没有对齐指令、依赖 `kern_stack_top` 已由 `boot_validate_and_prepare` 预检保证对齐"

## Probes

- 概念依赖图: §3.1 链接形态 → §3.2 解析器 → §3.3 栈顶 → §3.4 大页 → §3.5 收口 → §3.6 建根 → §3.7 跳转 → §3.8 接收；§4.1–§4.6 按同一顺序落到实现，未发现回边依赖。
- 引入顺序: 每个概念首次出现都在其依赖之后或带前向指针（§3.3 的 2 MiB 收口指向 §3.5，§3.6 的 Step 表由 §4.3 展开），顺序成立。
- 章末掌握物: 大纲 §3.1–§3.8 与 §4.1–§4.6 的「学会什么」在正文均有落点；Ch3 小结回收三类决策，Ch4 小结回收三阶段。
- 工作记忆负荷: §3.1 的生产交接形态段最重（已开 finding）；其余长段各自围绕单一主题，未再开 finding。
- 悬空概念: `KernelLayout` 只在 §4.3 代码里出现、从未命名（已开 finding）；`delta` 先见于 §3.1、到 §3.7/§4.4 才展开，属前向引用。
- 节序建议: §3.1→§3.8 与 §4.1→§4.6 的依赖顺序成立，不建议调序。
- 三架构对照: §3.1/§3.4/§3.5/§3.7/§3.8 与 §4.4 都有共同语义句；§4.6 的「不变量」列给出 J1–J4，共同语义已点明。
- 未落地前置: §4.3 `layout.virtual_base`/`physical_base`/`size` — `KernelLayout`（`os/kernel/src/boot_policy.rs`）没有在正文任何位置被命名，读者无法从 §3.1/§4.2 的 `kern_*` 字段名直接对上。
- 可删句: §3.2 末句「把解析错误与装载错误进一步分层属于后续分层设计」是全文唯一的未来承诺式表述，删去不影响已讲的错误边界。

SUBAGENT WORK END
