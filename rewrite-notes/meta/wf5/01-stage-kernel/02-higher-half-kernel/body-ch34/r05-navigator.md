<!-- wf5 {"body_sha": "c0513f38fe5b777dde0294daa62dc0e130d38f0de7eae98bceb28e2af77a5691", "commit": "bf01b7c2af2e23f656d3890997a51ee5dce1ffc5", "dispatch": "ses_wf502highebodych305naviga7158b37f2d3e", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r05-50e4a2aa/artifact/body-ch34-31ad9560.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r05-50e4a2aa/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r05", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §4.0 — 阅读基础只列三种链接形态、自建解析器与成对跳转契约，漏了 §4.3 依赖的大页能力、跨距收口与建根次序（§3.4–§3.6），按它跳读的读者会在 §4.3 缺前提。最小修法：补一条「§3.4–§3.6：大页能力、跨距收口与建根次序」。依据: §3.4, §3.5, §3.6
- [P3] §4.3 — 「两处实现约束」说「下面只说明当前守卫怎样避开它们」，但该段之后没有对应说明，指路落空。最小修法：删去这句，或改为「守卫是 Step 2 的 `if kern_virt != kern_phys` 与 Step 1 的窗口表，因果见 §3.6」。依据: §3.6, §4.3
- [P3] §4.4 — 括注「（§4.4 其二）」指向不存在的「其二」：本节没有其一/其二编号，读者无法定位。最小修法：改为「（见本节末「三条实现约束」）」或删去括注。依据: §3.7, §4.4

## Verdicts
- §3 OK — 依据: §3.0, §3.1
- §3.0 OK — 依据: §3, §3.8
- §3.1 OK — 依据: outline-ch34:§3.1, fact:fact#F1
- §3.2 OK — 依据: outline-ch34:§3.2, §4.2
- §3.3 OK — 依据: outline-ch34:§3.3, §3.5
- §3.4 OK — 依据: outline-ch34:§3.4, §4.3
- §3.5 OK — 依据: outline-ch34:§3.5, fact:fact#F1
- §3.6 OK — 依据: §3.7, §3.8, §4.3
- §3.7 OK — 依据: §3.6, §4.4
- §3.8 OK — 依据: §3.6, §4.5
- §失败现场： OK — 依据: §3.1, §3.2
- §4 OK — 依据: §4.0, §4.1
- §4.0 OK — 依据: §3.0, §4
- §4.1 OK — 依据: fact:fact#F1, §3.1
- §4.2 OK — 依据: fact:fact#F4, §3.2
- §4.3 OK — 依据: §3.6, §4.2
- §4.4 OK — 依据: §3.7, §4.3
- §4.5 OK — 依据: §4.3, §4.4
- §4.6 OK — 依据: fact:fact#F3, §3.1

## Probes
- 跳读点: §4.5.1 的「架构 × 链」五行表：查「谁建根表、谁开分页、交接值」直接读表，前后两段 `rust_image_main` 代码只在核对分道特性时回看。
- 结构判定: Ch3 与 Ch4 的节序基本一一对应（§3.1↔§4.1、§3.2↔§4.2、§3.6↔§4.3、§3.7↔§4.4、§3.8↔§4.5），可按「设计→实现」成对跳读。
- 回读点: §4.3 的 `enable()` 摘录按「置 NXE → 写 CR3 → 置 PG/WP → 置 PGE」的次序回读，三架构跳转差异集中在 §4.4 的表里。

SUBAGENT WORK END
