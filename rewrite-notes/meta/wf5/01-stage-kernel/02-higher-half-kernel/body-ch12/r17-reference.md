<!-- wf5 {"body_sha": "15c72484aeeb8d2813ac513810e624d9c715a4c6d84c6561c79098f477d97e19", "commit": "19fd8154321a16084e65feb109b126acbbb8f044", "dispatch": "ses_wf502highebodych117refere603456c4c656", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r17-75fd2327/artifact/body-ch12-12d330f9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r17-75fd2327/reference.prompt.md": 1.0}, "role": "reference", "round": "r17", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §1.1 — 术语速查不一致：本节写 `vaddr`/`paddr`，§2.2 与 ELF 程序头用的是 `p_vaddr`/`p_paddr`，按字段名检索会对不上。 — 最小修法：改成 `p_vaddr`/`p_paddr`，或注明这里是省略 `p_` 前缀的写法。 — 依据: §1.2, §2.1
- [P3] §2.2A — 对象落点表把 `pg_utils.o` 的「执行时地址」写成低半，但同节前文已说明它在普通清单里还有高半副本；只查表会误以为它只在低半执行。 — 最小修法：该行括注「unpaged 副本在低半；普通副本在高半」。 — 依据: §2.5
- [P3] §2.8 — J 索引只写 `J4 → §2.3`，漏了 §2.7 的 ARM32 换栈/跳转落点；按索引查 J4 的读者会跳过 §2.7。 — 最小修法：改成 `J4 → §2.3/§2.7`。 — 依据: §2.7, §1.2

## Verdicts
- §1 OK — 依据: outline-ch12:§Ch1 大纲（理论）, §1.2
- §1.0 OK — 依据: outline-ch12:§1.0, §1.1
- §1.1 OK — 依据: outline-ch12:§1.1, §1.2
- §1.2 OK — 依据: outline-ch12:§1.0, §2.5
- §1.3 OK — 依据: §1.1, §2.1
- §1.4 OK — 依据: outline-ch12:§1.2, §2.8
- §2 OK — 依据: outline-ch12:§Ch2 大纲（C 源码分析）, §2.0
- §2.0 OK — 依据: §2.1, §2.8
- §2.1 OK — 依据: outline-ch12:§2.1, fact:fact#F1
- §2.2 OK — 依据: outline-ch12:§2.2, fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — 依据: §2.1, §2.5
- §2.3 OK — 依据: outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — 依据: outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — 依据: §1.2, §2.2A
- §2.7 OK — 依据: outline-ch12:§2.7, §2.3
- §2.8 OK — 依据: §1.4, outline-ch12:§2.8

## Probes
- 缺数字: §2.5 的 `k_initial_stktop` 只给出 `0xF04xxxxx` 区间，没有具体值或 `nm` 查法，参考查阅时无法直接核对换栈目标。
- 速查项: 章末只有 J1–J4 索引与 §2.4.1 的位表，没有符号→小节索引；`k_initial_stktop`、`_kern_offset`、`LOADADDR` 仍需全文搜索。
- 回读: §2.5 判断栈是否落在映射范围内要回看 §2.4 的 4MB 取整，文中只给结论，回读一次可接受。
- 结构判定: 16 个位置都能从标题定位主题；§2.6 是编号空洞，只在 §2.0 有一句说明。

SUBAGENT WORK END
