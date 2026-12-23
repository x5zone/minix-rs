<!-- wf5 {"body_sha": "918026808aa91ef37c06116fec06c0bdb3c1f67c8b2d48f06772900783c015fa", "commit": "50daf4eee06ab565da662465c7e3369bf290a29b", "dispatch": "ses_wf502highebodych501instru32407b40d9a0", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r01-ef2bf904/artifact/body-ch5-4ffb92e9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r01-ef2bf904/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P0] §5.1 — 测试清单对不上当前源码：minix-elf 的复算命令 `grep -c '    fn test_' os/libs/minix-elf/src/lib.rs` 输出 23（文中 27），`grep -c '#[test]' os/boot-shim/src/loader.rs` 输出 47（文中 32），`test_load_segments_into_phys_memory_rejects_overlapping_elf` 与 `test_segment_iter_rejects_filesz_greater_than_memsz` 在源码里不存在，`load_segments_into_buffer_*` 实为四条（文中三条），且「28 条直接相关」没有复算口径。 — 按当前源码重算三处计数、逐条核对测试名；28 条给出名单或删掉精确数字。 — 依据: outline-ch5:§5.1
- [P2] §5.1 — 标题含「建表」，但全节只讲解析器与装载器；建表的宿主断言（`test_boot_flow_identity_and_kernel_map`）只在 §5.0/§5.4 被点名。 — 把建表断言纳入本节，或删掉标题里的「与建表」。 — 依据: outline-ch5:§5.1
- [P3] §5.0 — 表在 L0–L10、M1–M13 定义之前就使用 L4/L5/L7/L9/L10、M8/M10/M12/M13，且 J1 行把布局测试指向 §5.1（实为 §5.2）。 — 表前加「L 编号见 §5.2、M 编号见 §5.4」，并把 J1 行的布局测试改指 §5.2。 — 依据: §5.2, §5.4
- [P2] §5.2 — 节首把判定对象说成「boot-shim 装载内核时要读的字段」，但 L8（`arch_boot` 符号）与 L10（C 段归属）都不是 boot-shim 要读的字段。 — 改成「镜像布局不变量」，或先按装载字段/链接保留/C 段归属分组。 — 依据: outline-ch5:§5.2
- [P2] §5.2 — 失败链只讲到真机 `NoKernelPageSize`，缺大纲要求的「链接期 ASSERT 先红」与 L9 的两种情形（跨距大于/小于 `KERN_SIZE`）。 — 按大纲补全「ASSERT → L5 红 → `NoKernelPageSize`」并补 L9 两情形。 — 依据: outline-ch5:§5.2
- [P2] §5.2 — L5 反例段一句到底：并置 VMA 跨距、LMA 跨度、`kern_size`、L4 的等式、三脚本现状、将来填充会断等式与两种修法，工作记忆超载。 — 拆成「L5 查什么 → 阶梯查什么 → 为何现在相等、何时会断」三步。 — 依据: §5.2, outline-ch5:§5.2
- [P2] §5.2 — L9 行说 x86_64/riscv64 读 `bootface.rs`、aarch64 读 `bootface_a64.rs`，但 L9 实际对账 `bootface_common.rs` 的 `KERN_SIZE`，同一括注又说 x86_64 无直核面（§5.4 M10 重复了同一说法）。 — 改为「L9 对账 `bootface_common::KERN_SIZE`；`bootface`/`bootface_a64` 只是直核面的消费者」。 — 依据: outline-ch5:§5.2
- [P2] §5.3 — 标题里的「入口面」在正文从未定义（全文只出现在标题），读者不知道它指 `kmain` 入口抓取 SP/PC/FP 交给 `kmain_verify` 的验证点。 — 首句给出定义，或把标题改成「入口寄存器验证」。 — 依据: outline-ch5:§5.3
- [P1] §5.3 — 章首承诺「真机串口路标」、主线要讲「控制流怎样从低地址进入高半」，大纲要求列出 `kernel: v0 enter → step0 validate ok → step1+2 mappings ok` 并教「缺哪条卡在哪步」；正文只讲了 `-serial file:` 与 PASS 判定，没有路标序列与阶段推断。 — 补三条路标与缺失时的阶段读法。 — 依据: §5, outline-ch5:§5.3
- [P2] §5.3 — 贴了 25 行 Rust 节选：Ch5 的结构判据是「代码块：无」，注释被改写（非逐字引文），并带入 `kern_high`/`kernel_info` 等未解释标识符；五项判据后文已用散文重述，节选没有独立信息。 — 删围栏，用表格或散文给五项判据；要引文就逐字引用并标明范围。 — 依据: §5.3, outline-ch5:§5.3
- [P3] §5.3 — 「修正前是 `0x8020…`」是修复史，且 `higher_half.rs` 的注释里没有这条对照。 — 删「修正前」，只留当前判据与失败含义。 — 依据: §5.3
- [P2] §5.4 — 读者面混入过程语 `NK4-A`、`本轮复跑`、`三项均已闭合`、`已登记边界`、`下一次新增机制时继续按同一格式补行`，以及未引入的 `arch link.ld` 形态；M7 的「名单见 §5.1」也没有名单（§5.1 只有代表项）。 — 换成机制名/契约名，删修复史与维护指令；`arch link.ld` 要么在 §5.2 引入要么删；M7 改为「代表项见 §5.1」或补名单。 — 依据: outline-ch5:§5.4
- [P2] §5.4 — M9 说「真机门只证明启动链走到调度器，不区分入口路径」，而 §5.3 说 `test-higher-half` 停在 `kmain` 且入口面断言 SP/PC/FP；两处像在说不同的门，却没点名。 — 点名各自的门（`run_all` 的普通载体 vs `test-higher-half`），分别写证据边界。 — 依据: outline-ch5:§5.3, outline-ch5:§5.4
- [P1] §5.4 — M12 把 L0–L10 写成「一次性手工、非常驻 CI」，与大纲 §5.2 和设计 Ch4 的「由 CI 的 `kernel-layout-assertions` 作业执行（本地 `run_all.sh` 不调用）」相反，同一证据在章内有两种口径。 — 按大纲改为 CI 作业执行，手工复跑只作补充读数。 — 依据: outline-ch5:§5.2, code:§Ch4. 衔接声明
- [P2] §5.4 — 小结与术语用 `####` 挂在 §5.4 下（其余章是 `###`），读起来像 §5.4 的小结/术语而不是全章的。 — 提升为 `### 小结` / `### 术语`（或 `### 5.5`/`### 5.6`），与其他章同级。 — 依据: §5.4, outline-ch5:§构件声明

## Verdicts
- §5 OK — §5.1, §5.2, §5.3, §5.4
- §5.0 OK — outline-ch5:§5.1, §5.2, §5.3, §5.4
- §5.1 OPEN — 依据: outline-ch5:§5.1
- §5.2 OPEN — 依据: outline-ch5:§5.2
- §5.3 OPEN — 依据: outline-ch5:§5.3
- §5.4 OPEN — 依据: outline-ch5:§5.4, outline-ch5:§5.2

## Probes
- 新概念与依赖图: J1–J4（既有）→ 三层证据（§5.1 宿主、§5.2 布局、§5.3 真机）→ §5.4 反转核对；L/M 编号到 §5.2/§5.4 才落地。
- 引入顺序: §5.1 测试对象 → §5.2 布局断言 → §5.3 入口判据 → §5.4 覆盖状态；由便宜到贵，顺序合理。
- 章末掌握物: 小结三条覆盖 J1–J4 边界与两道门，但没回收「读路标反推阶段」和「J1–J4 → 证据层」表。
- 工作记忆负荷: §5.2 的 L5 反例段与 §5.1 的 28 条长句最重，其余靠表格分块。
- 悬空概念: 「入口面」只在 §5.3 标题；`NK4-A`、`arch link.ld` 形态只在 §5.4；`kern_high` 只在代码节选。
- 节序建议: 保留「宿主 → 布局 → 真机 → 反转核对」；把「失败现场」移到 M 表之前当读表问题，可少一次回读。
- 三架构对照: §5.2 的 L9、§5.3 的五项判据与捕获、§5.4 的 M8/M10/M11/M13 都先给共同语义再列架构表达式，未判「堆细节」。
- 构件判定: 大纲声明 Ch5 失败对照=无；正文的「砍掉…会怎样」是 §5.1–§5.3 教学要点要求的边界说明，不是独立构件；小结、术语、问题入口都在（小结/术语的层级见 Findings）。
- 未落地前置: §5.4 M11 的 `NK4-A` 全文没有定义，读者无法知道它指哪次寄存器覆写。
- 角色范围: 本报告判教学结构；§5.1 的计数核对属本单元 ch5-test-claims 维度，按当前源码复算给出。

SUBAGENT WORK END
