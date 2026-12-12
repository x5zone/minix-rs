<!-- wf5 {"body_sha": "cb42224be6c16bc949ee25fb3dd4fd991709bf9772af64233745b4e30a9592c7", "commit": "67a881b50a5a81c2d788c109300f0872d481e6d3", "dispatch": "ses_wf501bootbodych106refereffc0db9b8f50", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r06-6b60e324/artifact/body-ch12-45723ade.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r06-6b60e324/reference.prompt.md": 1.0}, "role": "reference", "round": "r06", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.3 — `发送侧` 在本节首次出现却没有定义（定义在 §2.2），读者要往后翻才能确定它指什么。 — 在首次出现处加半句「发送侧指 Rust 重写中产生引导数据的部分」，或把 §2.2 的定义前移。 — 依据: outline-ch12:§1.3, fact:fact#F3
- [P3] §2 — 开头说「把 Ch1 的四条不变量落到代码，只需要看 `kmain` 的第一段」，但 §2.1 还要看 `cstart` 边界、§2.2 还要看 `pre_init`/`get_parameters`。 — 改为「核心在 `kmain` 的接收段」，并保留后两节的范围说明。 — 依据: outline-ch12:§Ch2 大纲（C 实现）

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, fact:fact#F3
- §1.0 OK — outline-ch12:§1.0, fact:fact#F3
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F3
- §1.4 OK — outline-ch12:§1.4, fact:fact#F2
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F2

## Probes
- 缺数字: §2.1 只解释了 `strncmp` 的 40，没有给出 `board_id2name[]` 的条目数，速查板号映射时要另读 board.h
- 回读: §2.2 的字段表引用了 §2.0 第二次 `memcpy` 与 §2.1 的 I4 符号链，打开本节前需要先读 §2.0–§2.1
- 结构判定: §1.4 与 §2.3 两张表分工清楚（概念层/代码层），可分别跳转；小节粒度适合参考查阅
- 速查项: 章内没有符号索引，`get_value`/`mb_set_param`/`add_memmap`/`cut_memmap` 各只出现一处，靠正文检索即可

SUBAGENT WORK END
