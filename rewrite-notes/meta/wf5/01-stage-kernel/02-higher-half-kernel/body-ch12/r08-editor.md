<!-- wf5 {"body_sha": "34f43f91c363965630b0322b8d6c1598325f77feb9afe96adb2333fc63ad92f7", "commit": "5340bb9f1984a10d94be768763955dce8713c727", "dispatch": "ses_wf502highebodych108editor91ebf7d24fa5", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r08-3d54c0c9/artifact/body-ch12-bd52c5bd.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r08-3d54c0c9/editor.prompt.md": 1.0}, "role": "editor", "round": "r08", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §1.2 — J3 的可观测判据写成「…→`pg_load` 装根→`vm_enable_paging` 开分页…」，Ch1 里出现 C 函数名，违反「Ch1 不出现项目标识符」的骨架条目（同句已有「装根」「开分页」的中文职能名） — 删去两个符号名，只留「装根」「开分页」，符号落点留给 §2.4 — 依据: outline-ch12:§Ch1 大纲（理论）
- [P3] §1.0 — 导读与正文重复：首句「本章从链接、摆放、映射、进入四个时刻拆开同一份内核 ELF 的四个侧面」是 §1 开头段的复述，`PT_LOAD` 在 §1.0 定义后 §1.1 又定义一次 — 删导读首句；`PT_LOAD` 只保留一处定义（建议 §1.0），§1.1 改为直用 — 依据: §1, §1.0
- [P3] §1.1 — 同一对地址侧概念换名：§1.1 用「低半/高半」，§1.2 J1 用「低侧组/高侧组」，§2.1 用「低地址一侧」，§2.2A 表用「低一侧/高一侧」，且未说明「半」与「侧」是否同义 — 统一为一组（建议低侧/高侧），首次出现处定义一次 — 依据: §1.1, §2.2A
- [P3] §2.2 — 两处锚点写 `loadfile_elf32.c:loadfile`，但该文件里的定义是宏展开后的 `loadfile_elf32`（`ELFNAMEEND(loadfile)`），符号 `loadfile` 不在这个文件里，锚点不可核 — 改为 `loadfile_elf32.c:loadfile_elf32`（或正典形态 `[loadfile_elf32](path)`） — 依据: fact:fact#F4
- [P3] §2.4 — `CR0`/`CR4` 五个位的位号与含义在函数后的引用块讲一遍，§2.4.1 的表又完整讲一遍（PE/PG/PSE/PGE/WP） — 引用块只保留「读回-改位-写回」与 `CR3` 的角色，位值细节只留 §2.4.1 表 — 依据: §2.4

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OPEN — 依据: outline-ch12:§Ch1 大纲（理论）
- §1.3 OK — outline-ch12:§1.0
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — fact:fact#F1, §2.1
- §2.3 OK — outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — outline-ch12:§2.3, fact:fact#F3
- §2.6 OK — outline-ch12:§2.8

## Probes
- 可删句: §1.0 首句「本章从链接、摆放、映射、进入四个时刻拆开同一份内核 ELF 的四个侧面」与 §1 开头段重复，可删。
- 回读: §2.3 的 `call` 位移推导（`S − (P + 5)` 与补码回绕）需要回读两遍才能跟上。
- 结构判定: §2.0 已说明入口先于映射讲解的理由；与大纲旧编号不同不构成偏离。
- 锚点核验: anchor-zero-check 报 5/14 不可解析；其中 4 个是汇编标签（工具不识别标签定义），1 个 `loadfile` 是真名误（见 §2.2）。
- 读者操作指令: §2.2A 的三条复算命令实测输出 13/3/2，与正文一致。
- 路径写法: §2.2A/§2.5 的 `earm/…` 是缩写裸路径，其余处多用全路径；上下文可解，未判级。
- 取证腔: 正文未出现过程编号、日期或修复史；最接近取证腔的是 §2.2A 的复算块。

SUBAGENT WORK END
