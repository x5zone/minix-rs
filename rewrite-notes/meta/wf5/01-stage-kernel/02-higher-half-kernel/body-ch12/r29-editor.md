<!-- wf5 {"body_sha": "5b31ad9c0fdecaa9421a42669893b33c1e2d9df11c214282bef099883a8645df", "commit": "8a10c37ae382edc4f932aec2851a14d607afd4ac", "dispatch": "ses_wf502highebodych129editor3556cc28ea2d", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r29-854de161/artifact/body-ch12-9e5579ee.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r29-854de161/editor.prompt.md": 1.0}, "role": "editor", "round": "r29", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.2A 两段式布局：unpaged 段与高半段 — `ARM_SECTION_SIZE` 的出处路径 `minix3/minix/kernel/arch/earm/include/vm.h` 不存在，该宏实际定义在 `minix3/minix/include/arch/earm/include/vm.h` — 把路径改为 `minix3/minix/include/arch/earm/include/vm.h` — 依据: §2.2A 两段式布局：unpaged 段与高半段
- [P0] §2.4 — 修复句仍没有说明倒序后果，且把 961 号及之后页目录槽的终值写成 `0xF0400000 | …`；源码 `pagedir[pde] = kern_phys | …` 的 `kern_phys` 从 `0x00400000` 起，`0xF0400000 | …` 是恒等项的位模式 — 改为“若倒过来，`pg_identity` 会把 961 号及之后的槽写成 `0xF0400000 | …` 的恒等项，高半地址会被映射到物理 `0xF0400000` 而不是内核物理基址 `0x00400000`；现行次序使这些槽由 `pg_mapkernel` 写成 `0x00400000 | …` 的高半项” — 依据: fact:fact#F3

## Verdicts
- §1 OK — 依据: outline-ch12:§本质 / 大纲原则, outline-ch12:§构件声明
- §1.0 OK — 依据: outline-ch12:§1.0, outline-ch12:§构件声明
- §1.1 OK — 依据: outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — 依据: outline-ch12:§1.0, fact:fact#F1, fact:fact#F3
- §1.3 OK — 依据: outline-ch12:§1.0, outline-ch12:§构件声明
- §1.4 OK — 依据: outline-ch12:§1.2, outline-ch12:§构件声明
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, fact:pre
- §2.0 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OPEN — 依据: §2.2A 两段式布局：unpaged 段与高半段
- §2.3 OK — 依据: outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.4 OPEN — F-d2c76bbd6415
- §2.5 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — 依据: outline-ch12:§2.7
- §2.8 OK — 依据: outline-ch12:§2.8, fact:fact#F1, fact:fact#F3

## Probes
- 可删句: §2.4（2.4.1 表后）“I386_VM_USER 条目在 Ring 0 可用以 CR4.SMAP = 0 为前提：SMAP 禁止内核访问用户页数据，SMEP 只管取指、不拦数据访问（见本节正文）。”——该说明在 §2.4 正文已有，属重复可删。

SUBAGENT WORK END
