<!-- wf5 {"body_sha": "df923bbbc6f9dbfa097d4356342b15874c7931badc94811ca41854431dae1c29", "commit": "b74bd41e5fc5bc91bcc75bdcdc92cb642fad028f", "dispatch": "ses_wf501bootbodych101editor2bdae9a4210d", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r01-b95289aa/artifact/body-ch12-dd4298ff.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r01-b95289aa/editor.prompt.md": 1.0}, "role": "editor", "round": "r01", "rules": "5c1fcd6749d0d48e", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.1 — 末段“三个对象的产生者、消费者与可用窗口…”把前文已逐项说明的三对象来源/窗口再复述一遍，读者在进入 §1.2 前重复付费。 — 删去该段，或仅保留“复制先于使用见 §1.2”并并入 `kmessages` 段。 — 依据: outline-ch12:§1.1, fact:fact#F1
- [P2] §2.1 — “i386 与 ARM 的分支细节不展开”紧接着又展开 ARM 的 `svc #00` 边界，前后自相牵扯，读者分不清哪些分支算展开。 — 改为“i386 分支细节不展开；ARM 仅补一条不进入正常交接的边界：…”合并成一句。 — 依据: outline-ch12:§2.1, fact:fact#F2
- [P2] §2.2 — `add_memmap`/`cut_memmap` 说明与 bootstrap 记账、`kernel_allocated_bytes` 先扣减后页对齐时序挤在同一句，信息过载。 — 拆成两句：一句说明 `add_memmap`/`cut_memmap` 与 `bootstrap_start`/`bootstrap_len` 写入，一句单独说明 `kernel_allocated_bytes` 的扣减与随后页对齐时序。 — 依据: outline-ch12:§2.2, fact:fact#F5

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, outline-ch12:§Ch1 大纲（理论）, fact:fact#F1
- §1.0 OK — outline-ch12:§1.0, outline-ch12:§本质 / 大纲原则
- §1.1 OPEN — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F3, fact:fact#F4
- §1.4 OK — outline-ch12:§1.4, fact:fact#F1, fact:fact#F2
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, outline-ch12:§本质 / 大纲原则
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OPEN — 依据: outline-ch12:§2.1, fact:fact#F2
- §2.2 OPEN — 依据: outline-ch12:§2.2, fact:fact#F5, fact:fact#F1
- §2.3 OK — outline-ch12:§2.3, fact:fact#F2

## Probes
- 可删句: §1.1 “三个对象的产生者、消费者与可用窗口：`kinfo_t` 与 `kmessages`/`kmess` 由 `pre_init` 产生，副本是文件作用域暂存，只有在 `kmain` 把它复制到 `.usermapped` 最终副本之前可用（复制先于使用，见 §1.2）；`image[]` 由内核自带，不经过 loader，也没有这个窗口。”（与前文三段重复）

SUBAGENT WORK END
