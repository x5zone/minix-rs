<!-- wf5 {"body_sha": "036141e6115e5c422405418eb055f360ca3eb26a5a6140b51b003a7a231ad83c", "commit": "9627cb6deac0d63dec3007f863b05fbdea87d374", "dispatch": "ses_wf501bootfact01factadb2319852e65", "reads": {"prompt/briefs/fact-auditor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/scope/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/fact/r01-775f53bd/fact-auditor.prompt.md": 1.0}, "role": "fact-auditor", "round": "r01", "rules": "5c1fcd6749d0d48e", "unit": "fact", "upstream": {"scope": "8b952b2943bec5fe46bfda7034f9fccd37fc87401c045dfd5b2ac3e1954e046b"}} -->
## Findings
- [P2] fact#F2 — 断言“`get_board_id_by_name` 只把不认识的非空名字映射为 0；I4 不是“接收侧处理 NULL/缺省””中出现未定义标记 `I4`，读者无法从本 fact 文档或其上游 scope 知道 `I4` 指代什么，破坏 fact 的自足性。 — 最小修法：把 `I4 不是...` 改写为自足表述（例如“这不是接收侧处理 NULL/缺省”），或补上该标记的定义来源；不要留下无定义编号。 — 依据: scope:scope#本篇主线, scope:scope#边界补充

## Verdicts
- pre OK — 对照 scope:scope#本篇主线, scope:scope#边界补充；fact 未引入越界主张。
- fact#F1 OK — 对照 scope:scope#本篇主线, scope:scope#可核对锚点；逐条核对 head.S/pre_init/get_parameters/kmain/param.h/glo.h/usermapped_data/table.c，结论与 C 源一致。
- fact#F2 OPEN — 依据: scope:scope#本篇主线, scope:scope#可核对锚点
- fact#F3 OK — 对照 scope:scope#本篇主线, scope:scope#边界补充；kmain 接收形状与 cstart 边界归属均与 C 源/范围一致。
- fact#F5 OK — 对照 scope:scope#纳入范围, scope:scope#可核对锚点；get_parameters/add_memmap/cut_memmap 与 bootstrap 字段/扣减顺序与 C 源一致。
- fact#非主线（不在本篇展开） OK — 对照 scope:scope#排除范围, scope:scope#边界补充；非主线条目为边界/去处声明，规划路由已标注“非 C fact”并给出待建篇去处。
- fact#F4 OK — 对照 scope:scope#排除范围, scope:scope#本篇主线；minix3/minix/kernel 无 UEFI 符号，kmain 接收形状锚点成立。

## Probes
- 最强事实风险: F1 曾有“image[] 是 loader 载荷”的真实事故形态；本次复核 `minix3/minix/kernel/main.c:kmain` 的 `assert(sizeof(kinfo.boot_procs) == sizeof(image)); memcpy(kinfo.boot_procs, image, sizeof(kinfo.boot_procs));` 与 `minix3/minix/kernel/table.c:image` 静态表定义一致，且 `pre_init`/`get_parameters` 未写入 `boot_procs`，故“image[] 是内核自带表、kmain 覆盖 boot_procs”仍成立。
- 未读懂处: 无；本篇主线窄，C 锚点可直接定位。
- 可删句: 暂无必须删除的 C 事实句；仅 F2 的 “I4” 标记需自足化。

SUBAGENT WORK END
