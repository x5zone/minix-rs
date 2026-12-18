<!-- wf5 {"body_sha": "3d66fdf8d687af3078463bf5602c6e86ebc5233a19a6599001e320f2a8166710", "commit": "e23e3287d0b3201b38bf82448db63bf0cafa66a5", "dispatch": "ses_wf502highebodych106beginn84fd38ee8246", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r06-e4bc9749/artifact/body-ch12-604af658.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r06-e4bc9749/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r06", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings

- [P2] §2.2A — 段首称两架构「4MB 对齐判据语义相同」，紧接着的基址条目又说 ARM 不对齐 4MiB、不能套用 i386 判据，前后矛盾。最小修法：段首改为「VMA/LMA 分组语义相同，对齐判据按各自的映射粒度成立」。依据: outline-ch12:§2.1, fact:fact#F1
- [P3] §1.3 — 「与 01 篇的 1.3 节 同一套语义」中间多一个空格。最小修法：删掉空格。依据: outline-ch12:§1.0
- [P3] §2.4 — 「细表/粗档」「清单已切完/切除」与 SMAP/SMEP/TLB 未在本篇定义，只读本篇的读者会停顿。最小修法：首次出现处各补半句定义或缩写全称。依据: outline-ch12:§2.3, fact:fact#F3

## Verdicts

- §1 OK — 对照 outline-ch12:§本质 / 大纲原则
- §1.0 OK — 对照 outline-ch12:§1.0
- §1.1 OK — 对照 outline-ch12:§1.1
- §1.2 OK — 对照 outline-ch12:§1.0
- §1.3 OK — 对照 outline-ch12:§1.0
- §1.4 OK — 对照 outline-ch12:§1.2
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OPEN — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.3 OK — 对照 outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3, fact:fact#F1
- §2.6 OK — 对照 outline-ch12:§2.8

## Probes

- 未读懂处: §2.2 的 `LOADADDR(a) = ((a) & 0x07ffffff) + offset` 为什么恰好等于 `p_paddr`，正文只给了例子；我自己补出「0xF0000000 的高位被掩码清掉」才通。
- 回读: §2.3 的 `call` 位移推导（0xF0000000 量级 → 补码回绕）读了两遍才顺；「低侧总长 + 高侧段内偏移 − 调用点偏移 − 5」这一步对初学者偏快，但后文给了「只取量级」的台阶。
- 可删句: §2.5 开头对 `.short 0x526F` 的「另一个话题」解释与本节判据无关，读时打断一次。
- 结构判定: 四时刻（§1.1）→ J1–J4（§1.2）→ C 落点（§2.1–§2.5）→ 索引（§2.6）的链路成立，读完后能把每条 J 指回小节。

SUBAGENT WORK END
