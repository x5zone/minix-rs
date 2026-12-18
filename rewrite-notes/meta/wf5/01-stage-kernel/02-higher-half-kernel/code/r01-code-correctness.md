<!-- wf5 {"body_sha": "b2223baa5201acf5a029713c8d5e3b64304c88f31247420e5202f768aefd306e", "commit": "5aefb51be5b56f1603e8ee9a8a9530152d6f7894", "dispatch": "ses_wf502highecode01codecc60227dd7acf", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r01-bc51ffaf/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r01-bc51ffaf/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r01", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch3. 决策清单 — M-4 的代码锚点 `kernel_info.rs:fn kern_stack_top` 注释声称 `` `bootface`'s `.ld` pins `KERN_STACK_TOP` to the same expression ``，但全仓库没有任何 `.ld` 定义 `KERN_STACK_TOP`（grep 只命中该注释自身），且 `_start` 所用的引导栈顶 `kernel_boot_stack_top` 与 `kern_stack_top()`（等于收口后的 `__image_end`）并不相等 — 最小修法：把括注改指真实符号（`kernel_boot_stack_top` / `__image_end`）并说明两者不同，或删去该括注。

反例: os/kernel-image/aarch64.ld:__image_end — 试构造「栈落在 2 MiB 收口之外」的反例：若 `. = ALIGN(0x200000)` 排在 `kernel_boot_stack` 预留之前，`kern_stack_top` 就会低于栈顶；实际次序是栈预留 → `__bss_end` → `ALIGN(0x200000)` → `__image_end`，反例不成立，J2 的「栈在末段」成立。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4, §Ch1. 核心抽象, fact:fact#F1, body-ch12:§2.2A, body-ch12:§2.4
- §Ch1. 核心抽象 OK — §02-design.v4, fact:fact#F1, fact:fact#F4, body-ch12:§1.1, body-ch12:§2.2
- §Ch2. 四条不变量 OK — §02-design.v4, fact:fact#F1, fact:fact#F3, body-ch12:§1.2, body-ch12:§2.4
- §Ch3. 决策清单 OK — §02-design.v4, fact:fact#F4, body-ch12:§2.2A, body-ch12:§2.5
- §Ch4. 衔接声明 OK — §02-design.v4, fact:fact#F3, body-ch12:§1.3, body-ch12:§2.4

## Probes
- CE-01: PASS — evidence: 表：failures=[]；warnings 不含 CE-01
- CE-03: PASS — evidence: 表：failures=[]；warnings 不含 CE-03
- CE-04: PASS — evidence: 表：failures=[]；warnings 不含 CE-04
- 回读: §Ch2 J4 失败落点写「返回地址在新栈」，body-ch12 §1.2 同一行写「返回地址留在旧栈」；按「只跳不切」推演，失败形态应是返回地址留在旧栈，前者疑为笔误，请作者确认。
- 单一常量: os/kernel-image/src/gates.rs:dtb_bounded 用字面量 0x1_0000_0000 表达恒等 VA 上限，与 minix_arch::BOOT_IDENTITY_MAP_END 同值但未共用；上限若调整，两处会静默漂移（当前不构成阻断）。
- 未验证: os/kernel-image/check-layout.sh L8 以 legacy mangling 片段 minix_kernel9arch_boot 匹配符号；若工具链改用 v0 mangling 会假失败。本轮无交叉工具链，未能构建验证。

SUBAGENT WORK END
