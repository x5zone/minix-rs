<!-- wf5 {"body_sha": "9e239c66c17b3d3e1ac4b7b3711245a9752cbf05f0fa9408b8c84337bf8285f4", "commit": "43829b60159c1dbaa01b1be5b34abd97baa3b62b", "dispatch": "ses_wf502highebodych120naviga3696f55ffa6a", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r20-cf4c045e/artifact/body-ch12-4fce422e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r20-cf4c045e/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r20", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P3] §2.1 — 第 123 行把「`AT(ADDR(sec) - _kern_offset)` 与 `AT(_kern_phys_base)`」连着写了两遍，中间多出一个「这」，整句读不通。 — 删去重复的一段，只保留一处。 — 依据: outline-ch12:§2.1
- [P3] §2.2A 的 2.2A.1 标题「改名规则与段落点」里的「段落点」可读成「段落」+「点」，不像本节内容（对象改名后落到哪个段）。 — 改为「改名规则与对象落点」。 — 依据: outline-ch12:§2.2
- [P3] §2.4 末尾「Rust 侧对照」段的「上述前提」离它所指的 `CR4.SMAP = 0` 已隔百余行，读者无法就近确定指代。 — 把「上述前提」写成具体名字（如「`CR4.SMAP = 0` 这一前提」），或把该句移回 USER 那条旁边。 — 依据: outline-ch12:§2.3

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）
- §1.0 OK — outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.0
- §1.3 OK — outline-ch12:§1.0、fact:fact#F3
- §1.4 OK — outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OK — outline-ch12:§2.2、fact:fact#F1
- §2.3 OK — outline-ch12:§2.3、outline-ch12:§2.4、fact:fact#F2
- §2.4 RESOLVED — F-2f97f9c9e17d — "上界之下的空洞与保留区不在该条件内"
- §2.5 OK — outline-ch12:§2.3、fact:fact#F1
- §2.7 OK — outline-ch12:§2.7
- §2.8 OK — outline-ch12:§2.8

## Probes
- 跳读点: §2.2A.3 ARM32 差异对照（只追 x86 主线的读者可跳）与 §2.3 末尾的 ARM 栈归属段；ARM 入口/换栈的集中对照在 §2.7。
- 结构判定: 章首 §1.0、章中 §2.0 与章末 §2.8 三处地图齐全；§2.3 先于 §2.4 的次序在 §2.0 给出理由，§2.6 的缺号在 §2.7 说明。
- 回读: §2.4 末尾的「Rust 侧对照」段要回读前文才能确定「上述前提」指 `CR4.SMAP = 0`。

SUBAGENT WORK END
