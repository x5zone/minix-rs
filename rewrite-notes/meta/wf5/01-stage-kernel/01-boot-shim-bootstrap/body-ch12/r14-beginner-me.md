<!-- wf5 {"body_sha": "2130e849ef7cbb90d29d896a6c18cd00444dcb5a10d64b672f2726e46d85bf2c", "commit": "ea05681897273aaaf02945dffcde1f8bd26d1d8e", "dispatch": "ses_wf501bootbodych114beginn0b655ff34178", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r14-58cd025c/artifact/body-ch12-8111fe3b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r14-58cd025c/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r14", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.2 — 「构造侧」首用后到 §2.2 才与「发送侧」一起定义，初学者易混为同一角色 — 在 §1.2 表格前补一句定义两者 — 依据: outline-ch12:§2.2, fact:fact#F1
- [P3] §1 — 「进程镜像不是引导器载荷」漏了「表」字，字面会误导 — 改为「进程镜像表不是引导器载荷」 — 依据: outline-ch12:§1.1, fact:fact#F1
- [P3] §1.2 — 「后者」隔句回指，读者要回找 — 改为「而后者（交接之后系统是否跑得起来）还包括…」 — 依据: outline-ch12:§1.2
- [P3] §1.3 — 「本节只做 C 侧对照」与 riscv64 示意行相抵 — 改为「…，riscv64 行仅为契约示意」 — 依据: outline-ch12:§1.3
- [P3] §2.0 — 「每段代码都标出符号路径」是写作策略说明 — 删去该句 — 依据: outline-ch12:§2.0
- [P3] §2.1 — `BKL_LOCK` 链到使用点 `smp.c`（定义在 `spinlock.h`），且被一并归给 06 — 改链 `spinlock.h`；只把 `proc_init` 归 06 — 依据: outline-ch12:§2.1, fact:fact#F2

## Verdicts
- §1 OK — 依据: outline-ch12:§1.0, fact:fact#F1
- §1.0 OK — 依据: outline-ch12:§1.0, fact:pre
- §1.1 OK — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OPEN — 依据: outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — 依据: outline-ch12:§1.3, fact:fact#F2
- §1.4 OK — 依据: outline-ch12:§1.4, fact:fact#F2
- §2 OK — 依据: outline-ch12:§2.0, fact:fact#F1
- §2.0 OK — 依据: outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — 依据: outline-ch12:§2.3, fact:fact#F2

## Probes
- 未读懂处: §1 首段——`pre_init`、`kmain`、`image[]`、`kinfo.boot_procs` 同时出现，第一遍要回读 §1.1 才分清三者。
- 回读: §2.2 第 1 段把代表例、节选位置、earm、riscv64 与共同点压在一段，需读两遍；表格本身清楚。
- 结构判定: 三件套→四条不变量→三条路径→§1.4/§2.3 两表，递进成立；没有读不下去的段落。
- 外部知识缺口: multiboot、BSS、`.usermapped` 的大意需要前置知识；本篇用括注与 02/03 篇指路，缺口可控。
- 可删句: §2.0「每段代码都标出符号路径」可删；已写成 P3。

SUBAGENT WORK END
