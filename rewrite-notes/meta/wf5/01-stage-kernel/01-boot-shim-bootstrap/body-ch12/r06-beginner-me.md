<!-- wf5 {"body_sha": "19d9b6ff3fdc212b270ed2a2e34e06113230ff66122245aaa3db9489344d172f", "commit": "67a881b50a5a81c2d788c109300f0872d481e6d3", "dispatch": "ses_wf501bootbodych106beginn59a3450615a9", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r06-6b60e324/artifact/body-ch12-45723ade.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r06-6b60e324/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r06", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.1 — 把 `image[]` 的复制说成“kmain 不重新构造进程表”，与同章 `proc_init` 的“进程表初始化”混名，读者会误以为 kmain 不建进程表 — 改为“不重新构造进程镜像表 `image[]`” — 依据: §1.2, §2.1
- [P3] §1 — 开头把 `boot_procs` 叫作“进程表字段”，它是 `kinfo_t` 的字段，不是 `proc_init` 的进程表 — 改为“`kinfo` 的 `boot_procs` 字段” — 依据: §1.1
- [P3] §1.3 — earm 表格行把 `get_parameters` 的 `setup_mbi` 写在 `set_machine_id` 之前，箭头串读起来像 `get_parameters` 调 `set_machine_id`；正文顺序是 `pre_init` 先 `set_machine_id` 再调 `get_parameters` — 表格改为“pre_init 先 `set_machine_id` 解析板名，再调 `get_parameters`（首句 `setup_mbi`）” — 依据: §1.2, §2.1

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）, §1.0, fact:fact#F1
- §1.0 OK — 对照 outline-ch12:§1.0, §1.1；§1.0
- §1.1 OPEN — 依据: §1.2, §2.1（[P2] “进程表”与 `proc_init` 的进程表混名）
- §1.2 OK — 对照 outline-ch12:§1.2, fact:fact#F2；§1.1, §2.0
- §1.3 OK — 对照 outline-ch12:§1.3, fact:fact#F2；§1.2
- §1.4 OK — 对照 outline-ch12:§1.4；§1.1, §1.2, §1.3
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）, §2.0；fact:fact#F2
- §2.0 OK — 对照 outline-ch12:§2.0, fact:fact#F2；§2.1
- §2.1 OK — 对照 outline-ch12:§2.1, fact:fact#F2, fact:fact#F5；§2.0
- §2.2 OK — 对照 outline-ch12:§2.2, fact:fact#F5, fact:fact#F1；§2.1
- §2.3 OK — 对照 outline-ch12:§2.3, fact:fact#F2；§2.0, §2.1

## Probes
- 未读懂处: §2.2 的字段表把“kmessages（别名 kmess）字段”与“kmessages 消息缓冲区”分成两行，我第一次读时分不清哪一行是指针字段、哪一行是缓冲本体。
- 外部知识缺口: §1.3 的 Multiboot/bootargs 只给结构名与“引导器备好/键值串”的定位，我按上下文补出“Multiboot 是引导协议、bootargs 是命令行串”。
- 回读: §1.2 的 I3 需要对照 §2.1 的三步表才能确认 cstart 在 I4 映射与 I2 覆盖之后、BKL_LOCK/proc_init 之前。
- 结构判定: Ch1 三问→三对象→四不变量→路径对照，§1.4 自检表能回收；Ch2 两次 memcpy→I4/I2/I3→字段表，接收段边界清楚。
- 术语: “构造侧/发送侧/引导侧”三个词在 §1.3 与 §2.2 才分清；初次读到 §1.2 的 I4 时我用“产生者”括注过渡。

SUBAGENT WORK END
