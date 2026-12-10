<!-- wf5 {"body_sha": "f2fd4c1c452165653ec8587897919a475cd9d7d671ffb6371c9e667a7bcc7e33", "commit": "3fecf6bdf99b28a053cd0af9aaa239d957239b7d", "dispatch": "ses_wf501bootcode45designdec0553bf11d", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r45-29365d34/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r45-29365d34/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r45", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch1. 核心抽象 — KernelInfo 对 BootReport 的 Deref 是单字段转发：validate_view 本来就收 &BootReport，所以「校验体只有一份」不依赖 Deref，而 Deref 让带 authority 的接收类型也暴露了宽松门 validate_before_tables。→ 删 impl Deref for KernelInfo，内部调用写 &self.report，测试写 info.report.…。语义覆盖不减：九个字段与三个校验入口全在，只是显式经过 report。最小修法：删除该 impl 并改写两处内部调用与相关测试。依据: §Ch1. 核心抽象
- [P3] §Ch3. 决策清单 — P-7 落点的 kernel_virt_base_from 是单调用转发（getinfo_kinfo 一次，另有单测），直接内联 map(|ki| ki.kern_virt_base.0) 即可，语义覆盖不减。最小修法：删函数，把两处单测改为直接调 kinfo_payload。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch1. 核心抽象 OPEN — 依据: §Ch1. 核心抽象
- §Ch2. 四条不变量 OK — 依据: §01-design.v4, fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OK — 依据: §01-design.v4, fact:fact#F5
- §Ch4. 衔接声明 OK — 依据: §01-design.v4, fact:fact#F3

## Probes
- CE-01: PASS — evidence: 表：代码集 9 个 os/**/*.rs；failures: []；warnings 不含 CE-01；freeze_failures: []
- 删法: §Ch1. 核心抽象 的 KernelInfo::Deref 可整块删掉，validate_view 改收 &self.report 后语义覆盖不减（校验体仍只有一份）。
- 减法棘轮: 设计不带 SUBTRACTION-TABLE，无法按行数对账；按代码集清点的新增抽象（FileLoader/FileBytes、KernelImage/ValidatedKernelImage、BootStorage/BootReport/KernelInfo、SourceRecord 族、Wire 族、BootHandoffV1、KinfoStruct）都有命名理由，未见占位行。
- 范围疑问: kernel_info.rs 无 ValidationLevel/as_report，misc.rs 无 getinfo_kinfo_payload；按「范围裁决文件有问题」的全量口径审完。

SUBAGENT WORK END
