<!-- wf5 {"body_sha": "f8034f3bd1955d25d1bd6c3c06380706641347a05dc1cb3d5da5e48df03439ce", "commit": "1df7850dadd61df98c9ddcca253f3f022cd50b46", "dispatch": "ses_wf502highebodych302refere6cf85b2733e2", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r02-5f4c0afe/artifact/body-ch34-d5cd97bd.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r02-5f4c0afe/reference.prompt.md": 1.0}, "role": "reference", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "df744ef5ad3eed17d13eb2edfb86a4a16939ec2f1c3871287a61d73c6ad045a6"}} -->
## Findings
- [P3] §3.0 — J 映射写「J4 落 §3.8」，漏掉 §3.7；大纲把 J3/J4 铺在 §3.6/§3.7/§3.8，§3.8 自己也说「§3.7 讲这个契约本身」，按映射找 J4 会跳过 §3.7 — 改成「J4 落 §3.7/§3.8」
- [P3] §3.3 — 「两个基址由宿主测试 `bootface_bases_match_linker_scripts` 与 `.ld` 对账（…见 §3.5）」：§3.5 只讲跨距与 `KERN_SIZE`，没有这个测试，读者按指针找不到它 — 把「见 §3.5」改指真正列出该测试的节（§5.1/§5.2），或删掉指针只留测试名
- [P3] §3.4 — 「（`paging.rs` 的 fn map_huge 的常量与 fn map_huge）」同一函数名出现两次，读者会以为指两个函数（下文代码注释写的是「常量与守卫段」） — 第二处改成「守卫段」或删掉
- [P2] §4.3 — 末段仍写「jump_to_kmain 三架构均再对齐一次」，但 riscv64 实现只有 `mv sp`、没有对齐指令（F-b625ca7d5708 未清）；§4.4 的对照表已改成「依赖 kern_stack_top 已对齐」，两处矛盾 — 改为「x86_64/aarch64 在 asm 内再对齐；riscv64 依赖启动校验」 — 依据: code:§Ch4. 衔接声明
- [P3] §4.3 — Step 1 列表里「每个窗口按 2 MiB 取整，窗口内的设备 piece 置 `DEVICE`」这一条少了列表符号「- 」，渲染后会并进上一条 x86_64 子项，读者会把它当成 x86_64 专属规则 — 补上「- 」
- [P2] §4.5 — 共用段把 riscv64 口径当两面通用：「与 `riscv64.ld` 同源，L9 对账」漏了 aarch64 基址在 `bootface_a64.rs`（对 `aarch64.ld`）、基址由 `bootface_bases_match_linker_scripts` 对账（L9 只查跨距）；「跳 `kmain` 加 `delta`」也只属 riscv64，aarch64 用 `ldr` 取绝对值（§3.3/§4.4） — 按 riscv64/aarch64 拆成两句并回指 §3.3，`delta` 一句限定 riscv64 direct leg — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, code:§Ch3. 决策清单

## Verdicts
- §3 OK — 依据: outline-ch34:§本质 / 大纲原则, code:§Ch3. 决策清单
- §3.0 OK — 依据: §3.0, §3. Rust 设计决策
- §3.1 OK — 依据: outline-ch34:§3.1, fact:fact#F1
- §3.2 OK — 依据: outline-ch34:§3.2, code:§Ch1. 核心抽象
- §3.3 OK — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 RESOLVED — F-0d2068236049 — "`split_huge` 不在 `Paging` 而在 `HugePages`（带默认实现）"
- §3.5 OK — 依据: outline-ch34:§3.5, code:§Ch2. 四条不变量
- §3.6 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 RESOLVED — F-cc3ef3b1be34 — "实现不再本地断言：对齐由 `boot_validate_and_prepare` 预检"
- §3.8 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — 依据: outline-ch34:§构件声明, §3
- §4 OK — 依据: code:§Ch4. 衔接声明, §4. 实现详解
- §4.0 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）
- §4.1 RESOLVED — F-bdfcd16e37e2 — "当前 x86_64 的 `PT_LOAD` 为 4 个"
- §4.2 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OPEN — F-b625ca7d5708
- §4.4 RESOLVED — F-9d788c0cef8d — "—（依赖 `kern_stack_top` 已对齐）"
- §4.5 OPEN — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, code:§Ch3. 决策清单
- §4.6 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:pre

## Probes
- 缺数字: §4.3 的 Step 1 摘录只出现 `device_windows` 这个名字；它其实是 `build_bootstrap_root_and_enable` 的形参（调用点传 `identity_device_windows()`），摘录没有交代，读者要回读函数签名。
- 回读: §4.2「去掉重叠检测会怎样（第二处）」要先读同节前文 BSS 清零那条推演，才知道「第一处」指什么。
- 结构判定: §3.5「三档的判据与后果」表实为四行——第三档按回退档是否受支持拆成 panic 与 `FallbackUnsupported`，按「三档」数行会错位。

SUBAGENT WORK END
