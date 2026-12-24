<!-- wf5 {"body_sha": "74b6fba1603d95870ddb585d8a0b4a81e49319a90bc07043bb33415dac4d7956", "commit": "39156c7adc53b62f0355a79ba6b63c47c727bf0c", "dispatch": "ses_wf502highebodych139refere63555d229a8a", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r39-aac927ce/artifact/body-ch12-5f412f80.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r39-aac927ce/reference.prompt.md": 1.0}, "role": "reference", "round": "r39", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.3 — call 位移推导用到 `_kern_offset` 与 `. += _kern_offset` 却未给 §2.1 指针，冷打开本节需回读 §2.1 才能确认 `_kern_offset = 0xF0000000` 及“偏移后为高半段” — 在 `_kern_offset` 首次出现处补「（§2.1）」 — 依据: §2.3, §2.1
- [P3] §2.4 — `_kern_size` 的推导只写到 `. − _kern_vir_base` 与 4MB 取整，未写出它等于 J2 跨距式「末段 `paddr + memsz` − 首段 `paddr`」的一步，§1.2 的「推导与对账见 §2.4/§2.5」落点差一步 — 在 `_kern_size` 定义处补一句由 J1 共同平移量得到该等式的对账 — 依据: §2.4, §1.2
- [P3] §2.5 — 判定“落点在高半”所依赖的 `_kern_offset` 分组含义只在 §2.1 定义，本节写 `. += _kern_offset` 时无回指，冷打开 §2.5 需回读 §2.1 — 在 `. += _kern_offset` 或结论处补「（§2.1）」 — 依据: §2.5, §2.1

## Verdicts
- §1 OK — §1.0, outline-ch12:§构件声明
- §1.0 OK — §1.1, outline-ch12:§1.0
- §1.1 OK — §1.2, outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.0, §2.8
- §1.3 OK — outline-ch12:§1.0, outline-ch12:§Ch3（不在本篇）
- §1.4 OK — §1.2, outline-ch12:§1.2
- §2 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2.1, §2.8
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.1, §2.5
- §2.3 OK — outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — §2.4, outline-ch12:§2.3
- §2.7 OK — outline-ch12:§2.7, §2.8
- §2.8 OK — §2.1, §2.4

## Probes
- 缺数字: §2.3 的 call 位移式只把括号项称作「小量」，未给低半总长与 usermapped 两段跨度的数量级上界，参考核验 ±2^31 范围时缺一个可算的界。
- 回读: §2.3 与 §2.5 的 `_kern_offset` 含义要回 §2.1（已各记一条 P3 finding）。
- 结构判定: 交叉引用全部可落地（§3.1/§3.3/§4.1/§4.3/§4.4/§5.2 与 01 篇 §3.6/§4.9 均存在），§1.1/§2.0/§2.8 三处索引够跳查。
- 范围: 全文未提 riscv64；按 outline「riscv64 只作示意」与 Minix3 C 仅 i386/earm 可接受，但查 riscv64 入口需转 §4.4。
- 缺速查: §2.2A.2 只给改名总数 27，三个库清单的逐项名单与各自条数指路到 Makefile.inc，核对总数需离开本章。

SUBAGENT WORK END
