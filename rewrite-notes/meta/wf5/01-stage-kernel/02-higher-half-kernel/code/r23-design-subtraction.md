<!-- wf5 {"body_sha": "5c3f683484db295df706655ec2f5474c7374b5d5a952bc646903ff6c2bb1afd3", "commit": "0c5a6c5efaf550df01e340c70250cb7687e5d57e", "dispatch": "ses_wf502highecode23design9432fd657127", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r23-b07dbfb3/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r23-b07dbfb3/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r23", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §Ch2. 四条不变量 — `identity_piece_is_device` 的 `piece_len` 参数在全部调用点恒为 `DEV_PIECE`（2 MiB）：生产循环与两个宿主测试传入的都是 `1 << 21`，这是为不存在的第二种粒度预留的提前抽象，删掉后函数体直接用 `DEV_PIECE`，所有现有输入的判定结果逐点不变 — 最小修法：删除 `piece_len` 参数（连同两个测试实参），函数体改用 `DEV_PIECE`；同族的 `BootWindows::push_2m` 与 Step 1 的 `addr += DEV_PIECE` 循环已核，全仓没有第二处 2 MiB 粒度来源，`push_2m` 的对齐与溢出检查保留 — 依据: §Ch2. 四条不变量, body-ch12:§2.4

删法: §Ch2 os/kernel/src/lib.rs:fn identity_piece_is_device 的 piece_len 恒等于 DEV_PIECE（2 MiB）→ 删参数、函数体直接用常量；整族（BootWindows::push_2m、Step 1 的 addr += DEV_PIECE 循环）已核，无第二处粒度，其余无可整块删除的 trait/newtype/间接层。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — 对照 §Ch1. 核心抽象、§Ch2. 四条不变量、§Ch3. 决策清单、§Ch4. 衔接声明、body-ch12:§1.1
- §Ch1. 核心抽象 OK — 对照 §02-design.v4、body-ch12:§1.0、body-ch12:§1.1
- §Ch2. 四条不变量 OK — 对照 fact:fact#F1、fact:fact#F3、fact:fact#F4、body-ch12:§1.2、body-ch12:§2.4、body-ch12:§2.5
- §Ch3. 决策清单 OK — 对照 fact:pre、fact:fact#F1、fact:fact#F2、fact:fact#F3、fact:fact#F4、body-ch12:§2.1、body-ch12:§2.2、body-ch12:§2.3、body-ch12:§2.4、body-ch12:§2.5
- §Ch4. 衔接声明 OK — 对照 body-ch12:§1.3、body-ch12:§2.2、body-ch12:§2.5、body-ch12:§2.8

## Probes
- CE-01: PASS — evidence: 表：failures=[]（warnings 只有 CE-02/CE-05/CE-06/CE-08，不含 CE-01）
- CE-06: PASS — evidence: 本角色独立判定；HugePages 有 5 个实现（x86_64/arm64/riscv64/MockPaging/SimPaging）、HigherHalf 有 4 个实现（3 架构 + mock），没有单实现单导入者的 trait；新 newtype（PageSize/PageSupport/BootPageSupport）各自封非法态或携带独立事实；代码集内无注释掉的代码与无主 TODO；唯一减法点是上面那条 P3
- 结构判定: 设计 Ch1–Ch4 的每条落点（J1–J4、M-1..M-11、Ch4 边界）都能在代码集里解析到对应符号，无落空引用；`CheckedWindows` 已确认从 os/ 消失，`build_bootstrap_root_and_enable` 首句即 `BootWindows::check`
- 回读: check-layout.sh 的 L0–L10 与 .ld ASSERT 已逐条对读：L3 分 L3a/b/c、L9 三架构同判（跨距须恰好等于 KERN_SIZE）、L10 为 C 段归属，且 run_all.sh 不调用该脚本（CI 的 kernel-layout-assertions 腿执行）

SUBAGENT WORK END
