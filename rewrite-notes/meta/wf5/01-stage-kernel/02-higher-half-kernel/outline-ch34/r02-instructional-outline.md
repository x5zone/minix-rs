<!-- wf5 {"body_sha": "a21d76630b9a36472a672b69f305134fd3171f0f9fd4f938247c60fd35980fe1", "commit": "62f540b892bc0c3d8dcfc5691a806067685914b7", "dispatch": "ses_wf502higheoutline02instrua423da29d257", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch34/r02-f84866ff/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "outline-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P2] §3.3 栈顶派生 — 教学要点「先推公式，再用未对齐反例说明 2 MiB 收口」与 §3.5 的「先推公式，再用未对齐反例说明收口」只差「2 MiB」几个字，且对不上本节「学会什么」（推导栈顶、为何不能只依赖符号值）：2 MiB 收口是 §3.5 的主题，读者在两节各付一次。 — 最小修法：两节重新分工，§3.3 的教学要点写「先推 `kern_virt_base + kern_size`，再用三种脚本形态的符号值对照说明为何不能只读符号」，§3.5 保留 2 MiB 收口与 ASSERT。 — 依据: §02-higher-half-kernel — Ch3&&Ch4 大纲, §本质 / 大纲原则
- [P2] §3.4 大页能力与 HugePages — 只有结论，没有具体对照与失败形态，读者答不出「为何 split_huge 也归 HugePages」：既没说不归 HugePages 会怎样，也没列基础分页与 HugePages 各提供什么。 — 最小修法：补一条失败形态（大页分支散回各架构实现 → 策略与机制耦合）和一个最小对照（基础分页提供什么；HugePages 提供 map_huge 与 split_huge）。 — 依据: code:§Ch3. 决策清单
- [P2] §3.5 跨距收口与 ASSERT — 锚点只有 aarch64.ld/riscv64.ld 的 `__image_end`：「跨度字面量以 KERN_SIZE 为准」无锚点，三份 `.ld` 的 ASSERT 只锚了两份。 — 最小修法：补 `KERN_SIZE` 定义处的锚点（design 记为 `bootface_common::KERN_SIZE`），并把 x86_64.ld 的 ASSERT 锚上（符号名以脚本为准）。 — 依据: code:§Ch2. 四条不变量, fact:fact#F1
- [P2] §Ch3 大纲（Rust 设计决策） — 前言声明「本章覆盖 M-1–M-11」，但全篇没有 M-9 的落点（riscv64 条件 delta）：§3.6/3.7/3.8 只点名 M-5/M-10/M-11，§4.3/4.4 也没提，读者路径上这一项决策消失。 — 最小修法：前言把覆盖范围写实，并把 M-9 的归属指到 §4.3/4.4（riscv64 direct/resume 两条路径的 PC 视图不同）。 — 依据: code:§Ch3. 决策清单

## Verdicts

- §02-higher-half-kernel — Ch3&&Ch4 大纲 OK — §本质 / 大纲原则, code:§Ch2. 四条不变量
- §本质 / 大纲原则 OK — code:§Ch2. 四条不变量, fact:fact#F3
- §构件声明 RESOLVED — F-e7424e515bf8 — "装载地址 LMA：区分 VMA 与 LMA 才能读 AT()；自举根：开分页前建立的根页表；成对跳转：换栈与跳 kmain 必须同时成立"
- §Ch3 大纲（Rust 设计决策） OPEN — 依据: code:§Ch3. 决策清单
- §3.1 RESOLVED — F-d29a44d8d6b0 — "按装载地址（LMA）由谁负责来分三类"
- §3.2 RESOLVED — F-bdf4250deb94 — "决策理由只有两条：输入字节无对齐保证；错误变体可测"
- §3.3 OPEN — 依据: §02-higher-half-kernel — Ch3&&Ch4 大纲, §本质 / 大纲原则
- §3.4 OPEN — 依据: code:§Ch3. 决策清单
- §3.5 OPEN — 依据: code:§Ch2. 四条不变量, fact:fact#F1
- §3.6/3.7/3.8 映射与跳转契约 RESOLVED — F-64130711c0f8 — "自举根与映射按 J3 五步：Step1 恒等窗口、Step2 内核高半、Step2b 仅 aarch64、Step2c 设备窗口、Step3 enable"
- §Ch4 大纲（实现详解） OK — code:§Ch4. 衔接声明, fact:fact#F3
- §4.1/4.2 脚本落地与 ELF 摆放 RESOLVED — F-002162f14e33 — "例如 `kernel_boot_stack_top == __bss_end`、`KERN_SIZE` 与 `__image_end` 的 ASSERT 上界"
- §4.3/4.4 建根与成对跳转 RESOLVED — F-3427561eda51 — "开分页 Step1→Step3 的顺序约束与失败（开分页后取指 fault）"
- §4.5/4.6 完整路径与 C 对照 OK — fact:fact#F2, fact:fact#F3

## Probes

- 前置缺口: §3.1 — design M-2 只给三形态的 VMA 约定（x86_64 含物理基址、另两份不含），没给 AT() 的精确表达式；大纲里的「减 KERNEL_HIGH_BASE / 减 KERNEL_VIRT_BASE 加 KERNEL_PHYS_BASE」需正文用 .ld 锚点逐项核对。
- 结构判定: Ch4 各节都带一行失败形态，构件声明却写「无（失败对照归 Ch3 设计章）」；正文按「无独立对照节」处理，不要扩成第二次失败对照。
- 回读: §4.5/4.6 的失败形态提到 `cstart`，锚点里却没有它；正文需要一句 C 侧调用顺序，读者才能明白「误当入口」错在哪。

SUBAGENT WORK END
