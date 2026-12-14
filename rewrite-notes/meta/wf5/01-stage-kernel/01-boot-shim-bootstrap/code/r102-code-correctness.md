<!-- wf5 {"body_sha": "e587b054cb070a08f6a1cbc48338792271c549cc08548a741fdc95b9eb805d58", "commit": "3c9995080a6acfc3ac83ec28153d60ee73e0e24a", "dispatch": "ses_wf501bootcode102codecc9c5ef164c64", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r102-ce4806e1/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r102-ce4806e1/inputs/body-ch12-7e755af2.md": 1.0}, "role": "code-correctness", "round": "r102", "rules": "cfea16e1578182cf", "unit": "code", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch3. 决策清单 — `boot_params::normalize_param_buf` 的 `append_record` 允许最后一条记录恰好填满缓冲区（`end == out.len()`），此时 `param_buf` 末尾只有一个 NUL；C 的 `mb_set_param` 始终预留两个 NUL，`GET_MONPARAMS` 的 1024 B 定长副本一旦被 C 惯用法的 `find_key`/`monparams_dmp` 扫描就会读过数组末尾（`monparams_dmp` 还会写越界）。最小修法：`append_record` 要求 `end < out.len()`（留一字节作空记录终止符），并把 exact-fit 测试改为「留一字节才保留」。依据: §Ch3. 决策清单, fact:fact#F1

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OK — §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F1
- §Ch2. 四条不变量 OK — fact:fact#F2, body-ch12:§1.2
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, fact:fact#F1
- §Ch4. 衔接声明 OK — body-ch12:§1.3, fact:fact#F3

## Probes
- CE-01: PASS — evidence: 表：failures 为空；warnings 为 CE-02/CE-05/CE-06/CE-08（CE-08 REPORT），无 FAIL。
- 反例: os/libs/minix-boot/src/boot_params.rs:normalize_param_buf 在末条记录恰好填满 1024 B 时只写单个 NUL，C 的 find_key 会读到 param_buf[1024]。

SUBAGENT WORK END
