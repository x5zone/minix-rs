<!-- wf5 {"body_sha": "87993875e76162b23673ecf27646b6a657166e5c4e4649d687d01e070f35fccd", "commit": "5e2c602a1e2b56d17abdb842a064fc80ac387f55", "dispatch": "ses_wf501bootcode24codec477f17f627b3", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/code-correctness.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r24-919f34b0/code-correctness.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r24-919f34b0/inputs/body-ch12-0839851b.md": 1.0}, "role": "code-correctness", "round": "r24", "rules": "f96673e6b57d2938", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P3] §Ch1. 核心抽象 — 「i386 的地址空间限制」把 4 GiB 截断归因于 i386，但 earm 的 `add_memmap` 也有同一 `LIMIT 0xFFFFF000`（minix3/minix/kernel/arch/earm/pg_utils.c:add_memmap），读者会误以为 C 的 ARM 端口保留 4 GiB 以上内存 — 改为「Minix3 两个 32 位 C 端口（i386/earm）的 add_memmap 同值截断」，并同步 kernel_info.rs 的同句 @c-anchor — 依据: fact:fact#F5, §Ch1. 核心抽象
反例: §Ch2/memmap_source.rs — `/reserved-memory` 子节点的 `reg` 写「完整元组 + 8 字节残尾」时，fdt 0.1.5 的 `reg()` 在第二次 `u64()` 处静默结束，残尾保留声明没有 SourceRecord、也不报错，投影后的 free 表仍含该页。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 依据: §Ch1. 核心抽象, §Ch3. 决策清单, §Ch4. 衔接声明, fact:fact#F5
- §Ch1. 核心抽象 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F5, body-ch12:§1.1
- §Ch2. 四条不变量 OPEN — F-0477e08adec4
- §Ch3. 决策清单 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:fact#F3, fact:fact#F4, body-ch12:§1.3
- §Ch4. 衔接声明 OK — 依据: §01-design.v4 — 引导交接载荷（2026-11-21 重写轴）, fact:pre, body-ch12:§2.0

## Probes
- CE-01: PASS — evidence: 表：failures: []（代码集 9 个 os/**/*.rs 文件）
- 回读: D-I2 的取整句与 memmap_source.rs 的 push_span / declared_page_range / records_cover_mixed 逐字对照，方向与基准一致；截断尾元组仍无校验。
- 结构判定: 五个位置均有可解析落点；Ch3 八条决策的当前落点全部存在，未发现空锚点。
- 核对范围: Ch3 P-8 的「十条可观察分歧」指向尚未撰写的正文参数表小节，本轮只核对 boot_params.rs 自述的规则清单，未逐条对账。
- 范围: 已读 9 个代码文件、main.c、arch/i386/pre_init.c，并按需核对 arch/i386 与 arch/earm 的 pg_utils.c；未读其他章正文。

SUBAGENT WORK END
