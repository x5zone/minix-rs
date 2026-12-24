<!-- wf5 {"body_sha": "bbb9e9a94d401d11d084061e502df8fe48c8d5f44e71256a9b74843433e5af8b", "commit": "f8de10c5bd382f6f3594d218a452dedbe9880a9c", "dispatch": "ses_wf502highebodych128refereffffe6943327", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r28-108e4a84/artifact/body-ch12-cc83de2c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r28-108e4a84/reference.prompt.md": 1.0}, "role": "reference", "round": "r28", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.2A 两段式布局：unpaged 段与高半段 — §2.2A.3 提出 ARM32 映射粒度与 i386 不同却不给数值或锚点，读者在本章查不到 ARM 的 1MB section 粒度 — 在 §2.2A.3 第一条补「ARM 映射粒度为 1MB（`ARM_SECTION_SIZE`）」并锚到 `earm/include/vm.h` — 依据: §1.2、outline-ch12:§2.2
- [P3] §2.4 — §2.4.1 速查表未收正文引用的「G 位」（`I386_VM_GLOBAL`）与 SMAP/SMEP 前提，读者查不到位值或出处 — 常量表补 `I386_VM_GLOBAL` 一行（0x100，bit 8）并对 SMAP/SMEP 加一句脚注 — 依据: §2.4、fact:fact#F3
- [P3] §2.7 — 表格 x86-32 列汇总 §2.3 的入口寄存器与换栈指令，但本段只指了 §2.2A/§2.5，没有回 §2.3 的指针 — 在 §2.7 首段补「x86-32 侧细节见 §2.3」 — 依据: outline-ch12:§2.7

## Verdicts
- §1 OK — 对照 §1.0、outline-ch12:§1.0
- §1.0 OK — 对照 §1.0、outline-ch12:§1.0
- §1.1 OK — 对照 §1.1、outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 §1.2、outline-ch12:§1.0
- §1.3 OK — 对照 §1.3、outline-ch12:§1.0
- §1.4 OK — 对照 §1.4、outline-ch12:§1.2
- §2 OK — 对照 §2.0、outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照 §2.0、outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 §2.1、outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 §2.2、outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OPEN — 依据: §1.2、outline-ch12:§2.2
- §2.3 OK — 对照 §2.3、outline-ch12:§2.3、fact:fact#F2
- §2.4 OK — 对照 §2.4、outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 对照 §2.5、outline-ch12:§2.3、fact:fact#F3
- §2.7 OK — 对照 §2.7、outline-ch12:§2.7
- §2.8 OK — 对照 §2.8、outline-ch12:§2.8

## Probes
- 缺数字: §2.2A.3 写「ARM 侧映射粒度不同」但未给 ARM_SECTION_SIZE=1MB 的数值。
- 回读: §2.3 的 `call` 位移式依赖 §2.1 的段布局与 usermapped 跨度，需跨节回看一次。
- 缺失速查: §2.4.1 未收 `I386_VM_GLOBAL`（G 位）与 SMAP/SMEP 前提。
- 结构判定: §2.8 四时刻表与 J1–J4 索引可一跳定位到 §2.1–§2.7。

SUBAGENT WORK END
