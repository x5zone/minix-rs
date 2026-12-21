<!-- wf5 {"body_sha": "4ebe5efdfcc83dfcde166018334e04067c3d084d81b25b42f521937f269493f4", "commit": "1df7850dadd61df98c9ddcca253f3f022cd50b46", "dispatch": "ses_wf502highebodych302instru76fc596e7d3a", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r02-5f4c0afe/artifact/body-ch34-d5cd97bd.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r02-5f4c0afe/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "df744ef5ad3eed17d13eb2edfb86a4a16939ec2f1c3871287a61d73c6ad045a6"}} -->
## Findings
- [P2] §3.2 — 取舍表称“零堆分配、boot-shim 与内核早期都不依赖分配器”，但 §4.2 的 `compute_kernel_layout` 用 `Vec` 收集段表，前后矛盾。最小修法：改为“解析器接口零堆分配（返回迭代器）；调用方按需收集段表（boot-shim 收进 `Vec`）”。依据: outline-ch34:§3.2
- [P2] §4.3 — “`jump_to_kmain` 三架构均再对齐一次”与 §4.4 的表冲突：riscv64 的实现没有对齐指令，依赖 `kern_stack_top` 已对齐。最小修法：改为“x86_64/aarch64 在 asm 内再对齐一次；riscv64 依赖 `kern_stack_top` 已对齐”。依据: outline-ch34:§4.3/4.4 建根与成对跳转
- [P3] §3 章末小结 — 小结与失败现场的复算注释都说“三个消费者”，§3.2 却列出五个 crate、五类用途。最小修法：改成“多个消费者（§3.2 的五类用途）”或统一计数。
- [P3] §4.1 — “`.bss` 里的三个符号各有用处”后列了四个符号，下一条也说“这四个符号”。最小修法：改为“四个符号（两组）”。
- [P3] §3.7 — “`sp_aligned` 会在真机上当场红”把 `kmain_verify` 的入口检查说成真机检查。最小修法：改为“QEMU 载体的 `sp_aligned` 断言会当场失败”。

## Verdicts
- §3 OK — 对照 outline-ch34:§本质 / 大纲原则、§3.0
- §3.0 RESOLVED — F-031d3d382021 — "（J1 落 §3.1、J2 落 §3.3/§3.5、J3 落 §3.6、J4 落 §3.8）"
- §3.1 OK — 对照 outline-ch34:§3.1、§3.0
- §3.2 OPEN — 依据: outline-ch34:§3.2
- §3.3 OK — 对照 outline-ch34:§3.3、§3.0
- §3.4 OK — 对照 outline-ch34:§3.4、§3.0
- §3.5 OK — 对照 outline-ch34:§3.5、§3.0
- §3.6 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、§3.0
- §3.7 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、§3.0
- §3.8 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、§3.0
- §失败现场： OK — 对照 outline-ch34:§构件声明
- §4 RESOLVED — F-c0e1f0e1c5b7 — "设计落到代码后，关键是“哪份文件承担哪一步、按什么顺序执行”"
- §4.0 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）
- §4.1 RESOLVED — F-ee42482d75a5 — "漏收族的后果取决于孤儿节落在收口前还是收口后"
- §4.2 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.3 OPEN — 依据: outline-ch34:§4.3/4.4 建根与成对跳转
- §4.4 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转
- §4.5 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 RESOLVED — F-ea1f02c93155 — "C 侧启动顺序为 `multiboot_init` → `pre_init` → `kmain`"

## Probes
- 未落地前置: §3.4 理由（1）的 `A: BootArch` / `A::DmInstaller` 两个 bound 在本章没有定义，读者只能从上下文猜它们与 `Paging`/`DirectMap` 的关系。
- 结构判定: 节序与大纲一致（§3.1–§3.8、§4.1–§4.6）；未发现声明“不需要”的构件以别名残留。

SUBAGENT WORK END
