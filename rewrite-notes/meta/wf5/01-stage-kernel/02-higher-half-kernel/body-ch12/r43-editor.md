<!-- wf5 {"body_sha": "335dbeaaf2c2dd61a90d82e2040e3d64eb87be4701deebbedd23c1835b86be2b", "commit": "e22bf5aff811448fe48028b3351fc1675629ebc9", "dispatch": "ses_wf502highebodych143editor7613b61973e9", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r43-2d670ecc/artifact/body-ch12-9b4274ab.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r43-2d670ecc/editor.prompt.md": 1.0}, "role": "editor", "round": "r43", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "1dd77959724a07fa21e4823239c3439edbfc37e28fdec63cc2903ce1537e5b85"}} -->
## Findings
- [P3] §1.3 — 「高半初始栈与镜像尾派生的栈顶（推导见 §2.5）」把镜像尾派生栈顶的推导指向只证 C 段归属的 §2.5 — 改为「高半初始栈（段归属见 §2.5）与镜像尾派生的栈顶（推导见 §3.3）」 — 依据: §1.3, outline-ch12:§1.0, fact:fact#F3
- [P3] §2.2 — `internalize_phdr` 只写了字节序转换，漏掉 fact F4 的「按 32/64 位 ELF 宽度处理 `p_vaddr`/`p_paddr`」这一边界 — 补一句「按 ELF32/ELF64 宽度分别读取对应字段」 — 依据: §2.2, outline-ch12:§2.2, fact:fact#F4
- [P3] §2.3 — 第 314 行「漏包」不是通行技术表达，第 319 行「内存上界之上的全部条目」又与第 314 行边界条目仍被标记的说明相抵 — 「漏包」改「漏标」，第 319 行改「起点不早于 4MB 对齐后上界的条目」 — 依据: §2.3, outline-ch12:§2.3, fact:fact#F3
- [P3] §2.8 — 装载行「段体落在低半；哪些对象进低半由改名名单决定」把物理 LMA 的低半与 unpaged 段 VMA 的低半混在同一句 — 改为「各段体按 LMA 落到低物理区；哪些对象的代码/数据编进低半 unpaged 段由改名名单决定」 — 依据: §2.8, outline-ch12:§2.8, fact:fact#F1

## Verdicts
- §1 OK — §1, outline-ch12:§Ch1 大纲（理论）, outline-ch12:§构件声明
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — §1.1, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — §1.2, outline-ch12:§1.0, fact:fact#F3
- §1.3 OK — §1.3, outline-ch12:§1.0, fact:fact#F3
- §1.4 OK — §1.4, outline-ch12:§1.2
- §2 OK — §2, outline-ch12:§Ch2 大纲（C 源码分析）, outline-ch12:§构件声明
- §2.0 OK — §2.0, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §2.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — §2.2, outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.2A 两段式布局：unpaged 段与高半段, outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — §2.3, outline-ch12:§2.3, fact:fact#F3
- §2.4 OK — §2.4, outline-ch12:§2.4, fact:fact#F2, fact:fact#F3
- §2.5 OK — §2.5, outline-ch12:§2.3, fact:fact#F1, fact:fact#F3
- §2.7 OK — §2.7, outline-ch12:§2.7, fact:fact#F2
- §2.8 OK — §2.8, outline-ch12:§2.8, fact:fact#F1

## Probes
- 可删句: §2.3 第 5 条末句「上界之下的空洞与保留区不在该条件内」与下一条「上界之下的空洞与真实内存没有位级区分」重复，保留一处即可。
- 未读懂处: §2.4 第 2 条「push $0 是栈顶哨兵槽，与帧指针链无关」只给结论，需结合 §4.4 才明白回溯链终止槽与帧指针的区别。
- 回读: §2.1「AT(ADDR(sec) - _kern_offset) 与 AT(_kern_phys_base) 只在某段虚拟地址恰好为 0xF0400000 时相等」被两条列表隔开，需要回读才能接上后面的反例。
- 结构判定: 对照 outline-ch12 的构件声明，Ch1 四时刻与 J1–J4 建模完整，Ch2 按链接、装载、映射、进入用 C 节选讲清理论，小结与术语落位，未发现构件功能违规。
- 取证腔: §2.5 的「三处证据各排除一种可能」表偏审计报告口吻，但每行直接服务段归属结论，尚在可读范围。
- 重复: §2.8 末段复述 §2.7 与 §2.2A.3 的 ARM 差异，作为章末小结可接受。
- 详略: 对照 outline-ch12 的本质/大纲原则，Ch1 建模与 Ch2 的 C 事实、ARM32 对照都讲透，未见过浅。
- 读者操作指令: §2.3「不要把“省事”当成“必须”」属提醒而非操作步骤，其余未见让读者离开正文执行的指令。
- 超载段落: §2.3 第 4 条（I386_VM_USER 与 SMAP/SMEP）与 §2.5 末段（bootstrap 区间）较长，信息密度高但可读。
- 术语: §1.1/§2.1/§2.5/§2.8 的「树内自引导路径」与 Rust 侧「直核自引导」字面相近，但正文已括注为引导器、Ch3 沿用 boot monitor 说法，暂记观察。

SUBAGENT WORK END
