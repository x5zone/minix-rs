<!-- wf5 {"body_sha": "da3fd0014fd5076af98a440afa9c91c1d198a255b4ed1f7c365debed6b8b89ab", "commit": "fce5ba42c3ba59f82bdf40e81f3972fe7bef874a", "dispatch": "ses_wf502highebodych301refere43fec1cca08e", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r01-a8a74c30/artifact/body-ch34-29bf813c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r01-a8a74c30/reference.prompt.md": 1.0}, "role": "reference", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "df744ef5ad3eed17d13eb2edfb86a4a16939ec2f1c3871287a61d73c6ad045a6"}} -->
## Findings
- [P1] §3.4 — 把 `split_huge` 列进 `Paging` 的成员清单并据此说“24 个成员”（实际是 const 加 22 个方法，共 23 个），但它实际在 `HugePages`（本节摘录里也没有它），大纲 §3.4 还要求讲“为何 split_huge 也归 HugePages”。最小修法：从 `Paging` 清单删掉 `split_huge`、更正成员数，在 `HugePages` 摘录后补出它并给归入理由。依据: outline-ch34:§3.4
- [P2] §3.6 — 本节有 7 个候选符号（`AlreadyMapped`、`ExitBootServices`、`_start`、`arch_boot`、`arch_boot_impl` 等）却零锚点，参考读者无法从断言跳到源码。最小修法：至少给 `arch_boot`、`arch_boot_impl`、`AlreadyMapped` 各一处 `[symbol](path)`。依据: §3.6, code:§Ch2. 四条不变量
- [P2] §3.7 — 说“三份实现另在本地断言 `stack_top & 0xF == 0`（x86_64 另查 `(stack_top − 24) ≡ 8 (mod 16)`）”，但三份实现里没有这些断言；`sp_aligned` 只在 QEMU 测试路径的 `kmain_verify`（os/kernel/src/lib.rs）里检查入口 SP。最小修法：把这句改成对 `kmain_verify` 的描述，删掉“本地断言”的说法。依据: §3.7, code:§Ch4. 衔接声明
- [P2] §4.1 — “R4 之前”“旧工件”“本轮”是过程叙事，`R4` 在全文没有定义，旧工件的 `readelf` 读数也无法复算。最小修法：改成现状陈述（三类 `.l*` 节必须归并，孤儿节落点由链接器版本决定），删掉轮次与旧工件字样。依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- [P2] §4.3 — 说 `jump_to_kmain` 三架构均再对齐一次，但 riscv64 实现只 `mv sp`，没有对齐指令（源码注释：栈顶已由启动校验保证 16 字节对齐）。最小修法：改成“x86_64/aarch64 在 asm 内再对齐；riscv64 依赖启动校验”。依据: §4.3, code:§Ch4. 衔接声明
- [P2] §4.4 — 三架构对照表的 riscv64 行写 `li t0,-16` / `and sp,sp,t0`，本节 riscv64 摘录与实现里都没有这两条。最小修法：该格改为“—（栈顶已由启动校验保证 16 字节对齐）”。依据: §4.4, outline-ch34:§Ch4 大纲（实现详解）
- [P3] §3.7 — “第 1、2、4 行”与实际对应 Safety 三条的第 1、2、5 行不符（第 3 行才是返回类型）。最小修法：改为“第 1、2、5 行”。依据: §3.7

## Verdicts
- §3 OK — 对照 §3、outline-ch34:§本质 / 大纲原则
- §3.0 OK — 对照 §3.0、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.1 OK — 对照 §3.1、outline-ch34:§3.1
- §3.2 OK — 对照 §3.2、outline-ch34:§3.2
- §3.3 OK — 对照 §3.3、outline-ch34:§3.3
- §3.4 OPEN — 依据: outline-ch34:§3.4
- §3.5 OK — 对照 §3.5、outline-ch34:§3.5
- §3.6 OPEN — 依据: §3.6
- §3.7 OPEN — 依据: §3.7
- §3.8 OK — 对照 §3.8、outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — 对照 §失败现场：、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §4 OK — 对照 §4、outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — 对照 §4.0、code:§Ch4. 衔接声明
- §4.1 OPEN — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OK — 对照 §4.2、outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.3 OPEN — 依据: §4.3
- §4.4 OPEN — 依据: §4.4
- §4.5 OK — 对照 §4.5、outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — 对照 §4.6、outline-ch34:§4.5/4.6 完整路径与 C 对照

## Probes
- 缺数字: §3.0 的 J1–J4 判据只在 §1.2 定义，章内没有回指，速查到 §3.0 时无法就地确认四条不变量
- 回读: §3.1 的 L4 与 §4.1 的 L3b/L6a/L8 断言清单统一在本篇 §5.2，必须跳章回读
- 回读: §4.3 的 Step 编号沿用 01 篇 §4.1，Step 4 的 DM 边界在 01 篇 §1.4
- 未读懂处: §3.6 的 Step 2b/2c 一行与 §4.3 的 2b（aarch64 高半别名）/2c（设备窗口入自举根）分述要来回对照才能分开
- 结构判定: §3 开头只列三条线，§3.4–§3.8 不在其中，目录只能靠小节标题补
- 可删句: §3.2 第 144 行与第 189 行重复同一句 D2-01 未检查加法

SUBAGENT WORK END
