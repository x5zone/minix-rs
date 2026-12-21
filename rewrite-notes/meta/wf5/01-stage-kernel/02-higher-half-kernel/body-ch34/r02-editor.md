<!-- wf5 {"body_sha": "b5bbf2d6e57d361848839b175f65b5aef420435baf96897ec5d589cb84dc1a89", "commit": "1df7850dadd61df98c9ddcca253f3f022cd50b46", "dispatch": "ses_wf502highebodych302editor9e4dd6a6fd82", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r02-5f4c0afe/artifact/body-ch34-d5cd97bd.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r02-5f4c0afe/editor.prompt.md": 1.0}, "role": "editor", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "df744ef5ad3eed17d13eb2edfb86a4a16939ec2f1c3871287a61d73c6ad045a6"}} -->
## Findings
- [P2] §4.3 — 「`jump_to_kmain` 三架构均再对齐一次」不实：riscv64 的 asm 只有 `mv sp, {stktop}`，没有对齐指令（依赖 `kern_stack_top` 已 16 字节对齐，§4.4 的步骤表同此口径），函数内对齐的只有 x86_64（`and rsp, -16`）与 aarch64（经 x2 中转） — 最小修法：改为「x86_64/aarch64 在函数内再对齐一次，riscv64 依赖已对齐的 `kern_stack_top`」，或删去该分句 — 依据: §4.4, outline-ch34:§4.3/4.4 建根与成对跳转
- [P3] §4.1 — 「（该文已存在）」是写作过程注记，读者不需要知道被引文档的发布状态 — 最小修法：删去括注，保留链接
- [P3] §4.3 — 「当前实现把 `DEVICE` 接进窗口标志并补了断言测试」带修复史口吻（「补了」） — 最小修法：改为状态陈述，如「窗口标志含 `DEVICE`，并有断言测试覆盖」
- [P3] §3.2 — 「不存 `e_machine`（已删除）」中的「已删除」是删除史，读者不需要知道它曾经存在 — 最小修法：删去括注，或改为「本仓不读 `e_machine`」

## Verdicts
- §3 OK — 依据: outline-ch34:§本质 / 大纲原则, code:§Ch3. 决策清单
- §3.0 OK — 依据: outline-ch34:§本质 / 大纲原则, §3.1
- §3.1 OK — 依据: outline-ch34:§3.1, fact:fact#F1
- §3.2 RESOLVED — F-020b94c73a8b — "`SegmentIter::new` 与 `parse_phdr` 的表范围算式用 `checked_mul`/`checked_add` 并以 `PhdrOutOfBounds` 拒绝"
- §3.3 OK — 依据: outline-ch34:§3.3, fact:fact#F1
- §3.4 RESOLVED — F-17645f3dc6cf — "`Paging` 本身已有 23 个成员（`const PAGE_SIZE` 与 22 个方法"
- §3.5 RESOLVED — F-de5bf2e06c27 — "RISC-V 自引导面把跨距写成了常量 `0x40_0000`（4 MiB，`bootface_common.rs` 的 [`const KERN_SIZE`](os/kernel-image/src/bootface_common.rs:const KERN_SIZE)）"
- §3.6 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 RESOLVED — F-08cd6ce3ccad — "下表按顺序对上这三条（第 1、2、5 行），第 4 行是 ③ 附带的栈对齐预检（不是独立前置条件）"
- §3.7 RESOLVED — F-a399ccc3b784 — "实现不再本地断言：对齐由 `boot_validate_and_prepare` 预检，入口 SP 由 QEMU 载体 `kmain_verify` 检查，两处职责不同。"
- §3.8 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §失败现场： OK — 依据: outline-ch34:§构件声明, §3.5
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.0 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）, §4.1
- §4.1 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1
- §4.2 RESOLVED — F-528da8c97175 — "布局可按值取出（`layout()`）"
- §4.3 RESOLVED — F-1272f1059885 — "for range in windows.windows() {"
- §4.3 RESOLVED — F-49be3b141049 — "`AlreadyMapped` 的语义是“目标槽已有叶（任意尺寸）”，不是“重复映射”"
- §4.3 OPEN — 依据: §4.4, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.4 RESOLVED — F-0db712809557 — "`sub rsp, 8` 是 x86-64 的 psABI 垫片，推导见 §3.7。"
- §4.5 RESOLVED — F-dd988d0bc8d3 — "生产 `kmain` 用地址别名断言（接受 `.bss` 副本的高半或物理视图别名）"
- §4.6 RESOLVED — F-87c6f0e0fad8 — "C 侧启动顺序为 `multiboot_init` → `pre_init` → `kmain`；`pre_init` 里映射先于开分页。"

## Probes
- 可删句: §3.4「（`paging.rs` 的 [`fn map_huge`](<os/arch/src/x86_64/paging.rs:fn map_huge>) 的常量与 `fn map_huge`）」里的第二个 `fn map_huge` 与前文重复，可删。
- 结构判定: Ch3/Ch4 的构件与大纲声明一致——Ch3 有小结、术语与各节内联失败对照，Ch4 无失败对照，只留实现与 C 对照。

SUBAGENT WORK END
