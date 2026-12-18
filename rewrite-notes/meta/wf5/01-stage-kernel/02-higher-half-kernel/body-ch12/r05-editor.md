<!-- wf5 {"body_sha": "9872e8366e0d73457298f0b2f5af9e0ce3fdd5e33bba544aaa82f65e9f765657", "commit": "a60fd4796a6c1789a7b19dfa9fc6c19e5c57805d", "dispatch": "ses_wf502highebodych105editor75de69dba6ae", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r05-02c2e272/artifact/body-ch12-250c946c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r05-02c2e272/editor.prompt.md": 1.0}, "role": "editor", "round": "r05", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P0] §2.2A — 「head.o/pg_utils.o 等在普通清单里也有对应对象」对 head.o 不成立：head.S 不在 SRCS，head.o 只作 unpaged_head.o 的前置件、不参与链接。最小修法：把 head.o 并入 pre_init.o 的例子（只以 unpaged_ 副本入链），普通副本只举 pg_utils.o 等。依据: §2.2A
- [P3] §2.6 — 「见 01 篇的 2.2 节」指向的 01 篇 §2.2 讲的是「构造侧与接收侧共同字段」，不涉及引导监视器的 LOADADDR。最小修法：删掉该括注，或改指真正讲装载的锚点。依据: outline-ch12:§2.8
- [P3] §1.3 — 末段重复解释符号值与可访问性，与 §1.1 第 5 段同义（文中自己写「上文已经给出」）。最小修法：删去重复解释，只留与下一篇的衔接。依据: outline-ch12:§1.2
- [P3] §1.3 — 范围表把 `02-stage-vm/07-pagetable-struct.md` 写成当前目录相对路径，实际在 `rewrite-notes/02-stage-vm/` 下（同表其余项都在当前目录）。最小修法：改为 `../02-stage-vm/07-pagetable-struct.md`，或全表统一用仓库根相对路径。依据: outline-ch12:§1.0
- [P3] §2.0 — 「本节入口先于映射讲解」的「本节」指本章：§2.0 是导读，讲解入口的是 §2.3。最小修法：「本节」改「本章」。依据: outline-ch12:§Ch2 大纲（C 源码分析）
- [P3] §2.4 — 「前提是 CR4.SMEP = 0 且 SMAP 不拦数据访问」把 SMEP 也算成数据访问的前提；SMEP 只管取指，数据访问只看 SMAP。最小修法：改为「前提是 CR4.SMAP = 0（SMEP 只管取指）」。依据: outline-ch12:§2.3
可删句: §1.3 末段「区分方法已经在上文给出：符号值在分页开启前就确定，可访问性在分页开启后才成立。」与 §1.1 重复，可整句删去。

## Verdicts
- §1 OK — 对照 outline-ch12:§Ch1 大纲（理论）、outline-ch12:§构件声明
- §1.0 OK — 对照 outline-ch12:§1.0、fact:pre
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.0、fact:fact#F3
- §1.3 OK — 对照 outline-ch12:§1.0、fact:pre
- §1.4 OK — 对照 outline-ch12:§1.2
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）、outline-ch12:§构件声明
- §2.0 OK — 对照 outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F1
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F4
- §2.2A 两段式布局：unpaged 段与高半段 OPEN — 依据: §2.2A
- §2.3 OK — 对照 outline-ch12:§2.3、outline-ch12:§2.4、fact:fact#F2
- §2.4 OK — 对照 outline-ch12:§2.3、fact:fact#F3
- §2.5 OK — 对照 outline-ch12:§2.3、outline-ch12:§2.7
- §2.6 OK — 对照 outline-ch12:§2.8

## Probes
- 回读: §2.3 的 call 位移补码推导一段偏长，需回读一次；其余各节一遍可读。
- 结构判定: Ch1 四时刻与 J1–J4、Ch2 的 C 落点按章型齐全，未判 HARD；两处「不设独立失败对照节」是结构元注释，未写成 finding。
- 取证腔: 未见过程编号、日期或修复史；源码注释里的 FIXME 属原文引用，不算过程痕迹。

SUBAGENT WORK END
