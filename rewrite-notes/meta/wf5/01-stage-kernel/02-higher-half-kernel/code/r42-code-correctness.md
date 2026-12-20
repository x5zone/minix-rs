<!-- wf5 {"body_sha": "025e6c24cefe5069323f58db0efab08db5d98dbb216709592558aa0eb0dc8e20", "commit": "2b05b998fb2b1a4be52f1f82f32fb5fd4e184223", "dispatch": "ses_wf502highecode42codecb8fc9742a10c", "reads": {"os/arch/src/arch/paging_ext.rs": 1.0, "os/kernel-image/Cargo.toml": 1.0, "os/kernel-image/aarch64.ld": 1.0, "os/kernel-image/build.rs": 1.0, "os/kernel-image/check-layout.sh": 1.0, "os/kernel-image/riscv64.ld": 1.0, "os/kernel-image/src/bootface.rs": 1.0, "os/kernel-image/src/bootface_a64.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel-image/src/gates.rs": 1.0, "os/kernel-image/src/main.rs": 1.0, "os/kernel-image/x86_64.ld": 1.0, "os/kernel/src/arch/riscv64/higher_half.rs": 1.0, "os/kernel/src/boot/higher_half.rs": 1.0, "os/kernel/src/boot_alloc.rs": 1.0, "os/kernel/src/lib.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-elf/src/lib.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r42-6dd0c9a3/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/code/r42-6dd0c9a3/inputs/body-ch12-978f71b7.md": 1.0}, "role": "code-correctness", "round": "r42", "rules": "96a31eba71f10e3f", "unit": "code", "upstream": {"body-ch12": "978f71b720f5d952bdf1a71327292fa72b5c79945d8793af111f4be862b4b142", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
（无）
反例: §Ch2. 四条不变量 J2 — 试反驳「Rust 生产镜像跨距 2 MiB 对齐」：对三份已构建镜像跑 readelf，PT_LOAD 跨距均为 0x400000（余数 0）；`SKIP_BUILD=1 bash os/kernel-image/check-layout.sh all` 的 L5/L7/L9 也全 PASS，没有得到反例。

## Verdicts
- §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴） OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F1, fact:fact#F2, fact:fact#F3, fact:fact#F4, body-ch12:§1.2, body-ch12:§2.4, body-ch12:§2.5
- §Ch1. 核心抽象 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, §Ch2. 四条不变量, body-ch12:§1.1, body-ch12:§1.2
- §Ch2. 四条不变量 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F3, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.4, body-ch12:§2.5
- §Ch3. 决策清单 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F1, fact:fact#F4, body-ch12:§2.1, body-ch12:§2.2, body-ch12:§2.2A 两段式布局：unpaged 段与高半段, body-ch12:§2.3, body-ch12:§2.5
- §Ch4. 衔接声明 OK — §02-design.v4 — 内核镜像：布局、映射与进入高半（2026-11-21 重写轴）, fact:fact#F3, body-ch12:§1.3, body-ch12:§2.4, body-ch12:§2.5

## Probes
- CE-01: PASS — evidence: 表：failures 为空、freeze_failures 为空（代码集 12 个 os/**/*.rs 文件）；CE-02/CE-05/CE-06/CE-08 仅列为 warnings（语义项），无 FAIL
- 未读懂处: 无（18 个必读文件均从头读到尾）
- 可删句: 无（设计 Ch1–Ch4 每节都有被下游引用的内容）
- 回读: J1/J2 以三份已构建镜像的 readelf/nm 实测复核；J3/J4 对照 Step 1–4、BootWindows 与三份 higher-half 实现复核
- 结构判定: J1–J4 均有可观测判据与失败落点；M-1–M-11 的「当前落点」逐个在代码中存在
- 范围疑问: 无

SUBAGENT WORK END
