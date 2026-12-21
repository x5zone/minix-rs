<!-- wf5 {"body_sha": "ad7a62d7142d53bf0d5f27498de47db429fbe656067216ef806ffa3b34a905f0", "commit": "fce5ba42c3ba59f82bdf40e81f3972fe7bef874a", "dispatch": "ses_wf502highebodych301editor158160c45bc9", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r01-a8a74c30/artifact/body-ch34-29bf813c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r01-a8a74c30/editor.prompt.md": 1.0}, "role": "editor", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "df744ef5ad3eed17d13eb2edfb86a4a16939ec2f1c3871287a61d73c6ad045a6"}} -->
## Findings
- [P2] §3.1 — 正文混用 `direct leg`/`resume leg`/`direct 面`/`直核面`，`leg` 是「腿」的英文词面，中文读者没有通行依据 — 统一为「直核通路」「续接通路」，首次出现处定义一次，其余复指 — 依据: outline-ch34:§3.1
- [P0] §3.2 — 代码级描述与当前源码不符：`Elf64Ehdr` 节选列出 `e_type`/`e_machine`（实际只有 `e_entry`/`e_phoff`/`e_phentsize`/`e_phnum`，`e_type` 仅局部校验、`e_machine` 已删），`SegmentIter::new`/`parse_phdr` 已用 `checked_mul`/`checked_add` 而非「未检查加法」，`segment_spans` 也不拒绝 `paddr + filesz` 或 `mem_end < file_end` — 按当前源码重写这三处描述与节选，删 `e_machine` 表行 — 依据: code:§Ch3. 决策清单
- [P2] §3.2 — 正文夹带无定义的决策编号 `D2-09`/`D2-01`/`D2-06`/`D01-R9`，读者无法查证 — 去掉编号，只留决策本身的一句话说明 — 依据: code:§Ch3. 决策清单
- [P0] §3.4 — 称 `Paging` 有 24 个成员并把 `split_huge` 列入其中；源码 `Paging` 是 1 个常量加 22 个方法（共 23 个），`split_huge` 在 `HugePages` 且带默认实现 `Err(NotSupported)`，节选又恰好省掉了它，使「这里没有默认实现」失真 — 改为 23 个成员，把 `split_huge` 移回 `HugePages` 并说明它为何归那里（大纲 §3.4） — 依据: outline-ch34:§3.4
- [P1] §3.5 — 锚点 `os/kernel-image/src/bootface.rs:const KERN_SIZE` 不存在：`KERN_SIZE` 是 `bootface_common.rs` 的 `pub(crate) const`（第 32 行），`riscv64.ld` 的 ASSERT 注释也写作 `src/bootface_common.rs`；§3.3 用了同一个错误锚点 — 改锚点到 `os/kernel-image/src/bootface_common.rs:const KERN_SIZE`，并同步 §3.3 — 依据: code:§Ch3. 决策清单
- [P0] §3.7 — 称「三份实现另在本地断言 `stack_top & 0xF == 0`（x86_64 另查 `(top − 24) ≡ 8 (mod 16)`）」；三份 `jump_to_kmain` 里没有任何断言，对齐只由 `boot_validate_and_prepare` 与载体的 `kmain_verify` 检查，§4.4 节选说明「两条 16 字节对齐断言省略」同样不实 — 删去「本地断言」的说法，改为上游断言加 `kmain_verify` 的入口 SP 检查，并修正 §4.4 的说明 — 依据: code:§Ch2. 四条不变量
- [P2] §3.7 — 「下表按顺序对上这三条（第 1、2、4 行）」与表不符：三条 Safety 前置条件是第 1、2、5 行，第 4 行是栈顶对齐 — 改为第 1、2、5 行，并把栈顶对齐单列为第四条前置条件 — 依据: code:§Ch2. 四条不变量
- [P2] §4.1 — 「R4 之前……旧工件……本轮把三份脚本的归并补齐后，`PT_LOAD` 从 5 个回到 4 个」是迭代叙事，不是读者需要的知识 — 改成不带时态的规则句（未收 `.lrodata` 时它会成为孤儿段），删掉 R4、本轮与 5→4 的叙述 — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- [P1] §4.2 — `compute_kernel_layout` 节选与源码不逐字一致（源码是 `let iter = …`、`for seg_result in iter`，文中写成 `let mut iter`、`while let Some(seg_result) = iter.next()`），且正文称布局可经 `Deref` 读字段，`KernelImage` 并无 `Deref` 实现 — 按源码原样替换节选，删去 `Deref` 或补上实现说明 — 依据: code:§Ch4. 衔接声明
- [P2] §4.2 — 同段还带 `D2-01`/`D2-06`/`D01-R9` 等无定义决策编号 — 去编号，保留一句话的理由 — 依据: code:§Ch4. 衔接声明
- [P1] §4.3 — Step 1 节选把 `for range in windows.windows()` 写成 `windows.0`，并把 `DEV_PIECE` 的原文 `PageSize::MIB_2.bytes()` 写成 `1 << 21` — 按源码原文重写这两处 — 依据: code:§Ch4. 衔接声明
- [P2] §4.3 — 「源码注释仍按旧行为写……与三份 `map_huge` 实现不符；按真值优先序以实现为准」是评审记录，不是正文内容 — 移入评审报告，正文只按现行语义陈述 `AlreadyMapped` — 依据: code:§Ch2. 四条不变量
- [P2] §4.4 — x86_64 的 psABI 对齐推导在 §3.7 与 §4.4 各写一遍（`push 0`、`sub rsp, 8`、入口 RSP = stack_top − 24） — 保留一处（建议 §4.4），另一处只留结论与指针 — 依据: outline-ch34:§4.3/4.4 建根与成对跳转
- [P2] §4.5 — 第 1120 段一段千余字，混讲协议段与通路计数、两个收敛点、三架构发送尾跳、分配器转发，单段概念密度过高 — 按「计数」「收敛点」「发送尾跳」「分配器」拆成四个短段或列表项 — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照
- [P2] §4.5 — 「生产 `kmain` 用 `ptr::eq` 断言形参与 `KERNEL_INFO` 同址」不准确：`kmain` 用地址比较并接受 `.bss` 副本的高半或物理别名，不是 `ptr::eq`，也不是严格同址 — 改为「断言形参是同一 `.bss` 副本的高半或物理视图别名」 — 依据: code:§Ch4. 衔接声明
- [P1] §4.6 — 「失败现场如下」单列一段并给两条复算命令，保留了失败对照构件，而大纲声明 Ch4 失败对照为「无（归 Ch3 设计章）」 — 删去该段与复算命令（需要时并入 Ch3 的失败对照），Ch4 只留实现与 C 对照 — 依据: outline-ch34:§构件声明

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（Rust 设计决策）、code:§Ch3. 决策清单
- §3.0 OK — 对照 outline-ch34:§本质 / 大纲原则、code:§Ch1. 核心抽象
- §3.1 OPEN — 依据: outline-ch34:§3.1
- §3.2 OPEN — 依据: code:§Ch3. 决策清单
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch2. 四条不变量
- §3.4 OPEN — 依据: outline-ch34:§3.4
- §3.5 OPEN — 依据: code:§Ch3. 决策清单
- §3.6 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.7 OPEN — 依据: code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §失败现场： OK — 对照 outline-ch34:§构件声明、fact:fact#F1
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明
- §4.0 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、code:§Ch1. 核心抽象
- §4.1 OPEN — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OPEN — 依据: code:§Ch4. 衔接声明
- §4.3 OPEN — 依据: code:§Ch4. 衔接声明
- §4.4 OPEN — 依据: outline-ch34:§4.3/4.4 建根与成对跳转
- §4.5 OPEN — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OPEN — 依据: outline-ch34:§构件声明

## Probes
- 可删句: §4.5 第 1012 行「§3.1 的登记表是权威，本节只把装载、建根、跳转三步接起来，不重复按形态列表」与上一段末句重复。
- 未读懂处: §4.3 第 796 行的单个列表项同时讲窗口来源、AP 跳板、平台描述符、容量、push 策略与两条 [ARCH] 标注，一次读不完。
- 回读: §3.7 与 §4.4 两次推导 x86_64 的 psABI 对齐账，第二处几乎逐句重复。
- 结构判定: Ch3 按设计取舍、Ch4 按实现顺序展开，结构完整且内容不简略；问题集中在与当前源码不符的事实、过程痕迹与超载段落，不在讲得太浅。

SUBAGENT WORK END
