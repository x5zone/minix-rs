<!-- wf5 {"body_sha": "aa0da78303b2ea529143a5eceeee21aff264291a0565538cdf8388db5bee6efe", "commit": "ccec9d7c4eb290d88f3f0f16a210bf50bd28187a", "dispatch": "ses_wf502highebodych313referef4fa8efb1ee8", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r13-bcb2d4d0/artifact/body-ch34-f0c5d328.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r13-bcb2d4d0/reference.prompt.md": 1.0}, "role": "reference", "round": "r13", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P2] §4.1 — Ch4 只按 `x86_64.ld` 逐段读，aarch64/riscv64 的 `AT()` 算式在本章没有落点，读者读完仍写不出三份脚本的算式。 — 在 §4.1 补两式对照（`ADDR(sec) - KERNEL_VIRT_BASE + KERNEL_PHYS_BASE`），或明确指回 §3.1 并给出两式。 — 依据: §3.1, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- [P3] §3.0 — 缩写表缺 `RamAuthority`（内核入口签名与两处自引导 `arch_boot` 调用都在用），且 `kmain_verify` 与 `delta` 同一行、定义节写 §4.4/§5.3，而 §4.4 全节没有 `kmain_verify`，读者按行查会落空。 — 补 `RamAuthority` 一行（含义 + 定义节），把 `kmain_verify` 拆行并改指讲它的节（§5.3，或 §3.7/§4.5）。 — 依据: §3.0, §4.4, §4.5

## Verdicts
- §3 OK — §3, §3.0
- §3.0 OK — §3.0, outline-ch34:§本质 / 大纲原则
- §3.1 OK — §3.1, outline-ch34:§3.1, fact:fact#F1
- §3.2 OK — §3.2, outline-ch34:§3.2, fact:fact#F4
- §3.3 OK — §3.3, outline-ch34:§3.3, fact:fact#F3
- §3.4 OK — §3.4, outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — §3.5, outline-ch34:§3.5, code:§Ch2. 四条不变量
- §3.6 OK — §3.6, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.7 OK — §3.7, outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch4. 衔接声明
- §3.8 OK — §3.8, outline-ch34:§4.3/4.4 建根与成对跳转
- §失败现场： OK — §失败现场：, outline-ch34:§构件声明
- §小结 OK — §小结, outline-ch34:§构件声明
- §术语 OK — §术语, outline-ch34:§构件声明
- §4 OK — §4, §4.0
- §4.0 OK — §4.0, outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OPEN — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OK — §4.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — §4.3, outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.4 OK — §4.4, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.5 OK — §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F3
- §4.6 OK — §4.6, outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F2
- §小结 OK — §小结, outline-ch34:§构件声明
- §术语 OK — §术语, outline-ch34:§构件声明

## Probes
- 缺数字: §4.3 的 Step 1 窗口清单只给 `BootWindows` 容量 180，未给当前实际窗口数，读者无法判断余量。
- 回读: §4.5 的「BSS 清零的分工见 §4.2」还要再跳一次 §3.3（§4.2 自己写「分工见 §3.3」）。
- 可删句: §4.3 的括注「编码即上句 `flags_to_pte` 的 `PWT|PCD`」与上句同义。
- 结构判定: §3 与 §4 的节序连续（3.0–3.8、4.0–4.6），本轮 23 个位置都有对应标题。

SUBAGENT WORK END
