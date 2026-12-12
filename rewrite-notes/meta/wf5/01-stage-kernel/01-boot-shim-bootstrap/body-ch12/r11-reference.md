<!-- wf5 {"body_sha": "af93fac6b91a31dcf85086f98bd25a9de7446634a763b6a8cd04eed7be528439", "commit": "d331fd987e256244e7bfac6cbd95b3537c8473e2", "dispatch": "ses_wf501bootbodych111referec835417f8b0c", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r11-f0077a49/artifact/body-ch12-3dd9e7cd.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r11-f0077a49/reference.prompt.md": 1.0}, "role": "reference", "round": "r11", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1 — 章首段把「`kmain` 用 `image[]` 覆盖 `boot_procs`」同一分句连写两遍，读者会以为有两种覆盖动作 — 删去第二个「由 `kmain` 覆盖进 `kinfo` 的 `boot_procs` 字段」 — 依据: outline-ch12:§构件声明, outline-ch12:§本质 / 大纲原则
- [P3] §2.0 — 第一分句把「跳过第一次 `memcpy`」与「直接使用 `local_cbi`」并成一种情形，结论却落在全局 `kinfo`，速查时对不上 — 删去「直接使用 `local_cbi`」，让该分句只讲跳过复制后全局缺数据 — 依据: outline-ch12:§2.0
- [P3] §2.2 — 「bootstrap 指 02 篇定义的低端 unpaged 引导段」用双层括注且「02 篇」无链接，速查定义要重读并手找篇目 — 拆成两句，并把「02 篇」写成 [02 篇](02-higher-half-kernel.md) — 依据: outline-ch12:§2.2

## Verdicts
- §1 OPEN — 依据: outline-ch12:§构件声明, outline-ch12:§本质 / 大纲原则
- §1.0 OK — 对照 outline-ch12:§1.0、fact:fact#F1；三问与边界在开头两段内可查。
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1；三个对象各自带产生者、窗口与去向。
- §1.2 OK — 对照 outline-ch12:§1.2、fact:fact#F2；四条不变量一表四列，逐条可查。
- §1.3 OK — 对照 outline-ch12:§1.3、fact:fact#F2、fact:fact#F3；两条真实路径加一条示意分行列出，「实现各异、语义同一」有专段。
- §1.4 OK — 对照 outline-ch12:§1.4；自检表带「回指小节」，缺项行有答案。
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）、fact:fact#F2；章首段落到两次 `memcpy`，无绕路。
- §2.0 OK — 对照 outline-ch12:§2.0、fact:fact#F1；源/目标/长度一表可一跳命中。
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F2；I4→I2→I3 按代码顺序展开，末尾三步表可速查。
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F5；字段表逐行给判据与缺项后果。
- §2.3 OK — 对照 outline-ch12:§2.3、fact:fact#F2；五步清单带「出处节」，与 §2.1 同序。

## Probes
- 缺数字: §1.2 I2 — 只给 `sizeof(kinfo.boot_procs) == sizeof(image)`，未给 `boot_image` 条目数与单条字节数；查“两段到底多大”要跳 table.c/type.h。
- 缺数字: §2.2 — 字段表列了 10 行并注明“不是全集”，未给 `kinfo_t` 字段总数，读者无法估计覆盖比例。
- 回读: §2.2 — 判据列只写 I1/I2/I4，名称要回 §1.2 才想起；随机翻到本节至少回读一次。
- 回读: §2.3 — 表内“对应不变量”列同样只有编号，名称与判据要回 §1.2；出处节只指 §2.0/§2.1。
- 结构判定: §1.2/§2.0/§2.1/§2.2/§2.3 各有一张表，按对象、不变量、字段、步骤都能一跳命中；本章不需要通读。
- 未读懂处: §1.3 的“示意（非本仓库代码）”与同段“Rust 侧的真实目标之一”并置，先读成“仓库里没有 riscv64 代码”，要读完括注才排除。

SUBAGENT WORK END
