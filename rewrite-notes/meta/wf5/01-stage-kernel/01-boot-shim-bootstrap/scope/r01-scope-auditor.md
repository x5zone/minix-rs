<!-- wf5 {"body_sha": "d42a15fbcacbbfca9a65a7c4d807f32653226605525012eebc9877175a62ac6c", "commit": "cafdc089e860defab288227d179a977c110bc24f", "dispatch": "ses_wf501bootscope01scopec45392fe6b79", "reads": {"prompt/briefs/scope-auditor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/scope/r01-541320ae/scope-auditor.prompt.md": 1.0}, "role": "scope-auditor", "round": "r01", "rules": "da3526ce96ee793a", "unit": "scope", "upstream": {}} -->
## Findings
- [P2] scope#本篇主线 — ML-3 声称“多条构造侧路径如何收敛到同一 C 侧接收形状 `kinfo_t`”，但同条又把“具体生产链身份与数量（含辅助面）”推迟到 Ch3，且可核对锚点只给出 i386 的 `pre_init`/`get_parameters`/`multiboot_init` 与 earm 的 `set_machine_id`，未给出另一条可落地的构造侧路径锚点；该主线无法仅凭本篇锚点完整核对。最小修法：将 ML-3 收窄为“本篇只认领 `kinfo_t` 作为唯一 C 侧接收形状与接收侧不变量”，或补齐其他构造侧路径的 C 源锚点并限定“多条”的具体范围。 — 依据: scope#本篇主线, scope#可核对锚点

## Verdicts
- pre OK — 依据: pre, scope#本篇主线；篇名与“知识范围”定位清楚，无前置元信息缺失。
- scope#本篇主线 OPEN — 依据: scope#本篇主线, scope#可核对锚点
- scope#rerank 来源 OK — 依据: pre, scope#本篇主线；对照 rerank HY4 对 01-boot-shim-bootstrap 的定位（K-023/024/030 对应交接/KernelInfo）与本篇排除 UEFI/OpenSBI 细节、恒等映射等去向一致。
- scope#纳入范围 OK — 依据: scope#纳入范围, scope#排除范围, scope#边界补充；纳入项覆盖接收侧与构造侧所需 C 事实，且把 Rust 发送侧身份/数量明确推迟到 Ch3 fact/design。
- scope#排除范围 OK — 依据: scope#排除范围；五类排除均指名去处（03-kmain-cstart、08-system-init-boot-finish、02-higher-half-kernel、06-proc-init-boot-proc、待建 32-cross-module-contracts）。
- scope#锚点补充 OK — 依据: scope#锚点补充, scope#可核对锚点；补充锚点均为 C 源 `path:symbol`，且明确声明不写入 `os/` Rust 落点。
- scope#边界补充 OK — 依据: scope#边界补充, scope#本篇主线, scope#排除范围；明确 01 只认领到 `cstart` 调用前的接收侧动作，并区分 boot_procs 首次复制与 boot 循环后副本。
- scope#越界检查 OK — 依据: scope#越界检查, scope#本篇主线；仅声明边界与写作约束，未写入 Rust 设计取舍或 Ch3 失败对照内容。
- scope#可核对锚点 OK — 依据: scope#可核对锚点；逐项核对均存在于 minix3 C 源（`kmain`/`kinfo_t`/`pre_init`/`get_parameters`/`multiboot_init`/`add_memmap`/`cut_memmap`/`kmessages`/`image`/`get_board_id_by_name`/`BOARDVARNAME`/`set_machine_id`），无 `os/` 路径、无裸文件名锚点。

## Probes
- 最强边界风险: 01 与 03/08/02/06 共享 `main.c:kmain` 等符号锚点；已对照 03/08/02/06 scope，01 只认领 `cstart()` 前的接收侧复制与板号缺省，03 认领 `cstart`/env，08 认领 kmain 尾段回收与收尾，02 认领高半跳入时刻，06 认领 `image[]` 内容与 boot 循环，未见“双篇同锚点同主线”。
- 锚点核对: 用 grep 在 minix3 C 源确认 `kmain` 含 local_cbi/kinfo/kmess/boot_procs/board_id 复制与断言，且 `cstart()` 位于首次 boot_procs 复制之后、第二次复制之前。

SUBAGENT WORK END
