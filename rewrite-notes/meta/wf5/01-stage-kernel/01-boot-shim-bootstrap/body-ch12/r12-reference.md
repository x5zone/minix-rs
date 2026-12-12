<!-- wf5 {"body_sha": "ffa81ef0af35fc176883b0dfc0011f0776a4cbe05e2af0eba29bb9993aca49d3", "commit": "863d675309f6ac903c4bdd462f5ba2cc94a40d00", "dispatch": "ses_wf501bootbodych112referecf2bb51eebbc", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r12-8946a14c/artifact/body-ch12-db703bfd.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r12-8946a14c/reference.prompt.md": 1.0}, "role": "reference", "round": "r12", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.1 — 两个 `.usermapped` 全局链接的可见文本带「全局」前缀和空格，不符合「可见文本只写符号名」的锚点约定 — 把前缀移到链接外，链接文本只留 `kinfo`/`kmess` — 依据: outline-ch12:§1.1
- [P3] §1.3 — 「统一的取件抽象见 §3.5」未带章号，读者在 Ch1–Ch2 内按节号查找会落空 — 改为「Ch3 §3.5」 — 依据: outline-ch12:§1.3
- [P3] §2.1 — 「板名短名」把「板名」与「短名」直接叠在一起，读者要回读括注才知道指 `board_name=` 的短名 — 改为「板名（`board_name=` 的短名）」 — 依据: outline-ch12:§2.1
- [P3] §2.2 — 「分类与命名见 §3.6」未带章号，与 §1.3 的「Ch3 §3.6」不一致 — 改为「Ch3 §3.6」 — 依据: outline-ch12:§2.2

## Verdicts
- §1 RESOLVED — F-5e069ab80a3b — "内核自带的进程镜像表 `image[]` 在 `kmain` 中覆盖 `kinfo.boot_procs`"
- §1.0 OK — 依据: outline-ch12:§1.0, fact:fact#F3
- §1.1 OK — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — 依据: outline-ch12:§1.3, fact:fact#F3
- §1.4 OK — 依据: outline-ch12:§1.4, fact:fact#F1, fact:fact#F2, fact:fact#F3
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — 依据: outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F1, fact:fact#F5
- §2.3 OK — 依据: outline-ch12:§2.3, fact:fact#F2

## Probes
- 缺数字: §2.2 字段表只写「不是 `kinfo_t` 全集」，未给 `kinfo_t` 字段总数或本表覆盖数，读者无法判断省略规模。
- 回读: 从 §2.1 直接读时需要回看 §1.2 才能拿到 I4 的完整名称与三种破坏形态；正文已有「§1.2 的 I4 破坏形态」指针，跳转一次可达。
- 结构判定: 六张速查表（§1.2 判据、§1.3 路径、§1.4 自检、§2.1 顺序、§2.2 字段、§2.3 清单）覆盖本章主要查找路径，随机打开 §1.1/§2.0 也能按小节指针回到对应表。
- 未读懂处: 无，本章的接收对象、四条不变量与字段映射都能在两次跳转内定位。
- 可删句: §1.3 的「示意」段与表格 riscv64 行有重复，但重复承担「非本仓库代码」的强调，不建议删。

SUBAGENT WORK END
