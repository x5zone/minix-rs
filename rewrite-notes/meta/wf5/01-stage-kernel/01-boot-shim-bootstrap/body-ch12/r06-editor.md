<!-- wf5 {"body_sha": "e6d0c0c57a8033ad4311dc86608c6b39da9988f41cea9bf60618c0d69c8613b3", "commit": "67a881b50a5a81c2d788c109300f0872d481e6d3", "dispatch": "ses_wf501bootbodych106editor099ef1ebd10e", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r06-6b60e324/artifact/body-ch12-45723ade.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r06-6b60e324/editor.prompt.md": 1.0}, "role": "editor", "round": "r06", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §2.1 — I3 段末与 §1.2 I3 几乎逐字重复（「内部归 03/进程管理篇」「本篇只保留…」），读者第二次读到同一限定。 — 删去 §2.1 的重复说明，只留 `cstart` 在复制之后、`BKL_LOCK`/`proc_init` 之前的顺序事实。 — 依据: §1.2
- [P2] §2.2 — 「i386 专属的中间字段（如 `minix_panicking`）」的符号在 C 源中不存在（param.h 的字段是 `minix_panicing`），且该字段并非 i386 专属（通用 panic 路径也使用）。 — 改为 `minix_panicing` 并删去「i386 专属」，或换用确属 i386 的 `freepde_start`。 — 依据: outline-ch12:§2.2, fact:fact#F1
- [P2] §2.2 — 「`mbi` 是 loader 引导信息头，`module_list` 是 loader 模块表」把 i386 的代表例推广成共同接收形状；earm 的 `setup_mbi` 是从 bootargs 整形并填硬编码模块表，两者并非 loader 直接提供。 — 改为「`mbi` 是 multiboot 形状的引导信息头（i386 由引导器提供，earm 由 `setup_mbi` 整形），`module_list` 是模块表」。 — 依据: §1.3, fact:fact#F1
- [P3] §1.0 — 「在内核文件作用域暂存里整理出暂存副本」重复「暂存」，读起来绕。 — 改为「在内核文件作用域里整理出一份暂存副本」。 — 依据: outline-ch12:§1.0
- [P3] §1.3 — riscv 示意「设 `board` 键（同 earm 的 `set_machine_id`）」把定板号与写 `board` 键混为一谈；`set_machine_id` 只设 `machine.board_id`，键由 `get_parameters` 经 `mb_set_param` 写入。 — 改为「设板号并写入 `board` 键（`set_machine_id` + `mb_set_param`）」。 — 依据: fact:fact#F2
- [P3] §1.4 — 「不需要翻回前文」与同表「回指小节」及下段「如果某一行答不出来，回到对应小节」矛盾。 — 删去该短语，改为「先自答，再对照答案要点核对」。 — 依据: outline-ch12:§1.4
- [P3] §2.2 — 「`add_memmap`（[add_memmap](…)）」与「`cut_memmap`（[cut_memmap](…)）」先把符号写成反引号、再用同名链接，同一符号显示两次。 — 删去括注前的反引号符号，直接用链接。 — 依据: outline-ch12:§2.2

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§构件声明, fact:fact#F1
- §1.0 OK — outline-ch12:§1.0, fact:fact#F3
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F2, fact:fact#F3
- §1.4 OK — outline-ch12:§1.4
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F3
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OPEN — 依据: §1.2（I3 边界说明重复）
- §2.2 OPEN — 依据: outline-ch12:§2.2, fact:fact#F1
- §2.3 OK — outline-ch12:§2.3, fact:fact#F2

## Probes
- 结构判定: Ch1 的三对象→四不变量→三构造路径→自检，与 Ch2 的两次复制→I4/I2/I3→字段表→五步清单都成立；两章章首段与小结在位。
- 讲透判定: ML-1/ML-2 逐项有落点；ML-3 按 outline 只对照 x86-32、earm 两条 C 路径并以 riscv64 示意，未见讲得太浅。
- 构件判定: 大纲声明 Ch1/Ch2 失败对照「无」；正文的「破坏形态」列与 §2.0「失败形态」段是 §1.2/§2.0 判据内容，不按保留失败对照判。
- 中文惯用: 禁用词未命中；「取件」「构造侧」是全书/本章既有术语，未按生造词判。
- 参考手册判定: §2.2 字段表前有动机问题、后有缺项后果，不是符号罗列。
- 回读: §1.4「不需要翻回前文」与同表「回指小节」冲突，回读一次确认是措辞问题。
- 未读懂处: §2.2「字段若不按 §1.2 的 I1/I2/I4 投影到达」的「投影」要回读才懂是字段映射。
- 可删句: §1.1「三个对象的产生者与窗口差异已在上文逐项说明，这里只留一条线索」——过渡复述，后一句已给出 I1 与 §2.2 指向。
- 重复: 「不是 loader 载荷」全章约五次、「构造侧（产生者）」约六次，属同一限定的多次重复，收敛时可顺手压掉。

SUBAGENT WORK END
