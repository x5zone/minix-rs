<!-- wf5 {"body_sha": "8fe25c23c04ab7938e435e92aadebf94964a226f5797b144b0ca6e17b74aa336", "commit": "67a881b50a5a81c2d788c109300f0872d481e6d3", "dispatch": "ses_wf501bootbodych106instru5fd6de369a1d", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r06-6b60e324/artifact/body-ch12-45723ade.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r06-6b60e324/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r06", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.0 — 范围边界在首节列了 `prot_init`、`init_clock`、`kuserinfo` 等未解释符号，超出大纲的两类边界，首节名字负荷偏高 — 压成「`cstart` 内部初始化归 03 篇；链接布局、ELF 摆放、进入高半归 02 篇」 — 依据: outline-ch12:§1.0
- [P2] §1.1 — 以陈述代替大纲要求的三个概念问题（`kinfo_t`/`kmessages` 的「为什么暂存副本不能当最终全局」、`image[]` 的「为什么内核自带表不是 loader 载荷」），并在第三个对象处提前用了 §1.2 的「同尺寸核对」判据 — 三个对象各补一句概念问句，删去「在同尺寸核对之后」，把形状判据留给 §1.2 — 依据: outline-ch12:§1.1
- [P2] §1.3 — 表格说 `set_machine_id` 解析板名，示意步骤却说「设 `board` 键（同 earm 的 `set_machine_id`）」，同一节对同一函数的描述自相矛盾 — 改成「先由 `set_machine_id` 解析板名，再由参数写入路径设 `board` 键」 — 依据: outline-ch12:§1.3, fact:fact#F2
- [P3] §1.3 — 「填出的字段却一一对应」用 `mem_high_phys`、`user_sp` 作例子，但这两个名字在 Ch1/Ch2 没有定义也没有再用，属于悬空概念 — 删掉这两个例子，或各补半句说明 — 依据: outline-ch12:§1.3
- [P2] §1.4 — 「缺项」行答成「任一不变量被破坏；最易写反的是 I4」，没有按大纲的「缺项：<缺失的对象/不变量/路径行名；无则写“无”>」来写，读者无法用这一行做缺项自检 — 把答案改成「缺接收对象、不变量或路径任一行；无则写“无”」的清单模板 — 依据: outline-ch12:§1.4
- [P3] §1.4 — `kinfo_t` 行的「只在启动早期可用」指代不明：是暂存 `kinfo` 还是 `.usermapped` 最终全局 — 改成「暂存只在启动早期可用；最终全局是 `.usermapped` 副本」 — 依据: outline-ch12:§1.1, outline-ch12:§1.4
- [P2] §2.1 — 开头只写「按 I4→I2→I3 顺序展开」，没有说明这是 `kmain` 代码出现顺序、与 §1.2 的定义序不同，读者看不出两个顺序的关系 — 在开头补一句「按 `kmain` 代码出现顺序（I4→I2→I3），与 §1.2 的定义序不同」 — 依据: outline-ch12:§2.1

## Verdicts
- §1 OK — 对照: outline-ch12:§Ch1 大纲（理论）, fact:fact#F1
- §1.0 OK — 对照: outline-ch12:§1.0, fact:fact#F3
- §1.1 OPEN — 依据: outline-ch12:§1.1
- §1.2 OK — 对照: outline-ch12:§1.2, fact:fact#F2
- §1.3 OPEN — 依据: outline-ch12:§1.3, fact:fact#F2
- §1.4 OPEN — 依据: outline-ch12:§1.4
- §2 OK — 对照: outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — 对照: outline-ch12:§2.0, fact:fact#F1
- §2.1 OPEN — 依据: outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — 对照: outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — 对照: outline-ch12:§2.3, fact:fact#F2

## Probes
- 未落地前置: §1.0「换栈进入高半」依赖 02 篇的高半映射；本节只给篇名与链接，没有一句说明高半是什么，第一次读需要先补 02 的背景。
- 概念依赖: §1.0 三问 → §1.1 三对象 → §1.2 四不变量 → §1.3 三路径 → §1.4 自检；§2.0 I1 → §2.1 I4/I2/I3 → §2.2 字段表 → §2.3 五步清单，依赖链无环。
- 结构判定: Ch1 的「对象→不变量→路径→自检」与 Ch2 的「复制→I4/I2/I3→字段→清单」顺序成立；唯一需要前置说明的是 §2.1 为什么从 I4 开始。
- 回读: §1.2 的 I4 只点名 NULL 穿透，完整符号链留 §2.1；这是有意的前向引用，不算悬空。

SUBAGENT WORK END
