<!-- wf5 {"body_sha": "6d4ee3c9ff2a980bdde9534fd13c8d3aeb1043aaf3b51b30f1fd43c5d8f2945a", "commit": "db30924f7cc8f51ef32810798b48e2b676b3cb84", "dispatch": "ses_wf502highecode09designc8a8933d991e", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/arch/src/lib.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r09-ff0e8380/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r09-ff0e8380/inputs/body-ch12-978f71b7.md": 1.0}, "role": "design-subtraction", "round": "r09", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings

- [P3] §Ch3. 决策清单 — M-11 理由末句「未登记空洞保持可缓存的前提是运行期没有访问者，当前没有运行期断言」把两种情形压成一句：窗口外的空洞并不映射（访问即页错误，Step 1 只铺登记窗口），只有窗口内的非设备块才按可缓存映射 → 改成「窗口内非设备段按可缓存映射，窗口外不映射；两者都以运行期没有访问者为前提，当前没有运行期断言」，语义覆盖不减且与正文 §2.4 的两半一致。最小修法：按上述两句改写该句。依据: body-ch12:§2.4
- [P3] §Ch3. 决策清单 — 段首「本轮是决策表第二轮评审：M-1..M-10 相对上轮无变化；M-11 扩写，并入 Step 1 的 PDE 标志偏离，回应 F-66dfbb80510e。」与同表 delta 列逐项重复（M-1..M-10 每行都写「相对上轮无变化」，M-11 的 delta 已含扩写与 F 编号）→ 删掉整句，delta 列保留全部信息，语义覆盖不减。最小修法：删除该段首句。依据: §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）
- 删法: §Ch3 M-11 理由末句改为「窗口内非设备段按可缓存映射，窗口外不映射；两者都以运行期没有访问者为前提，当前没有运行期断言」；同节段首轮次摘要整句可删（delta 列已逐行保留）。核对范围：02-design.v4 全表、fact F1–F4、body §1.1–§2.8、os/kernel-image/* 与 os/kernel/src/lib.rs 的 Step 1–3。

## Verdicts

- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — fact:fact#F1, fact:fact#F3, body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch1. 核心抽象 OK — body-ch12:§1.1, §Ch2. 四条不变量
- §Ch2. 四条不变量 OK — fact:fact#F1, fact:fact#F3, body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.5, §Ch2. 四条不变量
- §Ch4. 衔接声明 OK — body-ch12:§1.3, body-ch12:§2.3, body-ch12:§2.7

## Probes

- CE-01: PASS — evidence: 表：failures=[]，warnings 不含 CE-01（代码集为 11 个 os/**/*.rs 文件，crate 根 no_std 边界无失败项）

SUBAGENT WORK END
