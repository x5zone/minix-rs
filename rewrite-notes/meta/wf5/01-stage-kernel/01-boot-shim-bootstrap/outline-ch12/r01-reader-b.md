<!-- wf5 {"body_sha": "7539b7455078c5db392ee0ec9cbf3dc7709195fd5e19aea4d106f9b4afef0c0c", "commit": "cf70b957e0b1441a6e5d08aaf01afc2b3c305850", "dispatch": "ses_wf501bootoutline01reader6590ada2dd04", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch12/r01-fdfea7b0/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r01", "rules": "5c1fcd6749d0d48e", "unit": "outline-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "scope": "8b952b2943bec5fe46bfda7034f9fccd37fc87401c045dfd5b2ac3e1954e046b"}} -->
## Findings
- [P1] §本质 / 大纲原则 — 本质把构造侧路径固定为“三条（x86-32、earm 真实 + riscv64 一条示意）”并写成 ML-3 在 Ch1/Ch2 的结论，与 scope 约定“构造侧路径身份与数量（含辅助面）不在 Ch1/Ch2 核对、由 Ch3 锚定”冲突 — 最小修法：保留 x86-32/earm 两条 C 侧真实路径对照与 riscv64 示意标注，但把固定计数/身份表述改为“路径身份与数量由 Ch3 锚定；本篇仅对照已证实的 C 侧路径并以 riscv64 作契约示意” — 依据: scope:scope#本篇主线, fact:fact#F3
- [P1] §构件声明 — Ch1 构件声明把“x86-32、earm 两条真实 + riscv64 一条示意”写成固定路径身份与数量，与 scope ML-3 把路径身份与数量交由 Ch3 锚定的边界冲突 — 最小修法：术语候选与小结改为“多条构造侧路径，身份/数量由 Ch3 锚定；本篇对照 x86-32/earm C 侧真实路径并以 riscv64 作契约示意” — 依据: scope:scope#本篇主线, fact:fact#F3
- [P1] §1.3 — §1.3 将 riscv64 示意路径与两条真实 C 路径并列为固定“三条构造路径”总数，超出 scope ML-3 给 Ch1/Ch2 的核对边界 — 最小修法：保留两条真实 C 路径对照与 riscv64 示意标注，但删除固定总数/身份结论并明写“总身份与数量见 Ch3” — 依据: scope:scope#本篇主线, fact:fact#F3
- [P1] §1.4 — 自检表把构造路径固定为“3 行（x86-32、earm 两条真实 + riscv64 一条示意）”并总写“三条构造路径”，与 scope ML-3 冲突 — 最小修法：改为“构造路径行覆盖本篇对照的 x86-32/earm C 侧真实路径与 riscv64 契约示意行；路径身份/数量以 Ch3 为准” — 依据: scope:scope#本篇主线, fact:fact#F3
- [P1] §2.2 — §2.2 再次固定“三条构造路径（x86-32、earm 真实 + riscv64 示意）”并将其当作共同接收清单口径，与 scope ML-3 的 Ch3 锚定边界冲突 — 最小修法：改为“本篇对照的 C 侧真实路径与 riscv64 示意”，并指向 Ch3 对身份/数量的锚定 — 依据: scope:scope#本篇主线, fact:fact#F3
- [P2] §2.2 — §2.2 正文写了“earm 由其 pre_init/get_parameters 走另一套参数来源写入暂存 kinfo”，但代码锚点只列 i386 的 pre_init/get_parameters、pg_utils 与 kmain/param.h，缺少支撑该 earm 构造侧陈述的锚点 — 最小修法：在 §2.2 代码锚点补充 `minix3/minix/kernel/arch/earm/pre_init.c:pre_init`、`minix3/minix/kernel/arch/earm/pre_init.c:get_parameters`，或把该句收窄为不作 earm 构造侧断言 — 依据: fact:fact#F2

## Verdicts
- §01-boot-shim-bootstrap — Ch1&&Ch2 大纲 OK — 对照 scope:scope#本篇主线 与 scope:scope#纳入范围，标题与范围限定在 Ch1&&Ch2、交接接收主线一致。
- §本质 / 大纲原则 OPEN — 依据: scope:scope#本篇主线, fact:fact#F3（ML-3 路径身份/数量越过 Ch3 锚定边界）。
- §构件声明 OPEN — 依据: scope:scope#本篇主线, fact:fact#F3（Ch1 构件声明路径计数表述越过 Ch3 锚定边界）。
- §Ch1 大纲（理论） OK — 对照 scope:scope#本篇主线(ML-1/ML-2/ML-3) 与 scope:scope#边界补充，章目标落在接收契约理论。
- §1.0 OK — 对照 scope:scope#排除范围、scope:scope#边界补充，三问开场与 cstart/02 边界清楚，未提前命名破坏形态。
- §1.1 OK — 对照 fact:fact#F1（pre_init 暂存 kinfo/kmess、kmain 两次复制、image[]/boot_procs 身份）与 scope:scope#可核对锚点；检验依赖边 §1.0→§1.1（先有问题/范围再定义对象）成立。
- §1.2 OK — 对照 fact:fact#F2（I1-I4 代码落点与失败形态）与 scope:scope#边界补充；检验依赖边 §1.1→§1.2（I1/I2 使用的暂存 kinfo/kmess/image[] 身份依赖 §1.1 定义）成立。
- §1.3 OPEN — 依据: scope:scope#本篇主线, fact:fact#F3, fact:fact#F1（检验依赖边 §1.2→§1.3 成立，但路径总数/身份越界）。
- §1.4 OPEN — 依据: scope:scope#本篇主线, fact:fact#F3（检验依赖边 §1.3→§1.4 成立，但计数表述越界）。
- §Ch2 大纲（C 实现） OK — 对照 scope:scope#本篇主线、scope:scope#纳入范围，章目标落在 C 接收侧兑现。
- §2.0 OK — 对照 fact:fact#F1、fact:fact#F2（两次 memcpy 与 I1）与 scope:scope#可核对锚点；检验依赖边 §1.2→§2.0（I1 兑现依赖 §1.2 判据）成立。
- §2.1 OK — 对照 fact:fact#F2（get_value NULL、board_name 映射、assert/cstart 顺序）、scope:scope#锚点补充；检验依赖边 §2.0→§2.1（承接两次复制后再展开 I4/I2/I3）成立。
- §2.2 OPEN — 依据: scope:scope#本篇主线, fact:fact#F2, fact:fact#F5（路径计数越界且 earm 构造侧陈述缺锚点；检验依赖边 §2.1→§2.2 成立）。
- §2.3 OK — 对照 fact:fact#F2、scope:scope#边界补充，清单回指 §2.0–§2.1 且不重复 §1.4/§2.2；检验依赖边 §2.2→§2.3（索引收束前文代码层）成立。
- §审查 OK — 对照 scope:scope#越界检查 与 outline-review 要求对应的上游条目（本章大纲范围与边界）；审查节本身为流程声明，无新增事实主张。
- §Ch3（不在本篇） OK — 对照 scope:scope#排除范围、scope:scope#越界检查，失败对照留在 Ch3 边界清楚。

## Probes
- 盲重建分歧: 无；我从本质重建的节序为 1.0 问题/边界→1.1 接收对象→1.2 不变量→1.3 构造路径对照→1.4 自检，2.0 I1 代码落点→2.1 I4/I2/I3 落点→2.2 字段映射→2.3 代码清单，与实际节序一致。
- 依赖边: 检验 §1.1→§1.2（I1/I2 的暂存 kinfo/kmess/image[] 身份依赖 §1.1 定义）成立；另检验 §1.2→§1.3（“I1–I4 对每条路径同一适用”依赖 §1.2 定义）成立。
- 本章越界: 未发现 Ch3 设计取舍/Rust 命名（bootface/shim/UEFI）被当作 Ch1/Ch2 证据；主要边界风险是 ML-3 路径身份/数量越过 scope 预留给 Ch3 的锚定（见 F-ML3-SCOPE）。

SUBAGENT WORK END
