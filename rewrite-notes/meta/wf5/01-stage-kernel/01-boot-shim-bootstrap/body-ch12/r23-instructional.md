<!-- wf5 {"body_sha": "52e4766fc94b96625acf09975a51a477dd8517fbf2587436fc1a7ea8220923c1", "commit": "8d896fe105483eb26bd6fbf8b99dd8883a19d19b", "dispatch": "ses_wf501bootbodych123instru2e86b246a1f2", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r23-dbc901e5/artifact/body-ch12-8b82a4e6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r23-dbc901e5/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r23", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.1 — 三件套的交接链按 i386 的 `multiboot_init` 和 `get_parameters(ebx, &kinfo)` 传参叙述，未标明这是 x86-32 参考路径，读者可能把它当成所有架构共用的入口。 — 在段首加「下面以 x86-32 参考路径为例」，或把 `multiboot_init` 限定为「x86-32 启动汇编」。 — 依据: outline-ch12:§1.1, fact:fact#F1
- [P3] §1.2 — 「`cstart` 必须在复制之后、下游进程初始化之前运行（大内核锁入口与进程表初始化，见 §2.1；I3）」的括注容易被读成 `cstart` 本身是大内核锁入口/进程表初始化。 — 改为「（下游边界 `BKL_LOCK`/`proc_init` 见 §2.1；I3）」。 — 依据: outline-ch12:§1.2, fact:fact#F2
- [P3] §1.3 — 「填出的字段却一一对应（内存区间、模块、板名与键值串）」把「板名」并列进 `kinfo_t` 字段清单；板名实际是 `param_buf` 里的一个键值。 — 改为「内存区间、模块、键值串（板名是 `param_buf` 的一个键）」。 — 依据: outline-ch12:§1.3, fact:fact#F1
- [P3] §1.4 — 自检表 `kinfo` 行答「暂存只在启动早期可用」，比 §1.1 的窗口（`pre_init` 到 `kmain` 之间）更粗，作为自检答案不够精确。 — 改为「暂存只在 `pre_init` 到 `kmain` 之间可用」。 — 依据: outline-ch12:§1.4, fact:fact#F1
- [P3] §2.1 — 「作为实参传给 `get_board_id_by_name` 的 `strncmp`」把两级调用压成一句，读者可能以为 NULL 直接传给 `strncmp`。 — 改为「作为实参传给 `get_board_id_by_name`，再进入其中无守卫的 `strncmp`」。 — 依据: outline-ch12:§2.1, fact:fact#F2

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, outline-ch12:§构件声明
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§构件声明
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F1
- §1.4 OK — outline-ch12:§1.4, fact:fact#F2
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, outline-ch12:§构件声明
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F3

## Probes
- 未落地前置: §1.2 I1 / minix3/minix/kernel/main.c:kmain — 「BSS 自检」只作为顺序锚点出现（`assert(bss_test == 0)`），正文没有说明它检查什么、为什么复制必须排在其后，读者只能按黑箱接受。
- 概念依赖: §1.0 三问 → §1.1 三对象 → §1.2 四不变量 → §1.3 三路径 → §1.4 自检；Ch2 按 I1→I4→I2→I3 的代码序展开，主线依赖链完整，边界前置 `BSS 自检` 另见上条。
- 工作记忆: §1.1 的 `kinfo_t` 字段清单与 `kmessages` 双对象段最密；§1.4/§2.3 两张表提供了回收点，负荷可接受。
- 结构判定: 构件声明对照通过——Ch1/Ch2 小结均在场（§1.4/§2.3 后的 `#### 小结`）；无独立的「问题入口/前置基础/失败对照/最小复算/术语表」段（§1.2 破坏形态、§2.0 失败形态是大纲要求的不变量说明）；§1.3 明写「实现各异」「语义同一」。
- 节序建议: 维持 §1.0→§1.1→§1.2→§1.3→§1.4 与 §2.0→§2.1→§2.2→§2.3；§2.1 内 I4→I2→I3 与代码出现序一致，无需改序。

SUBAGENT WORK END
