<!-- wf5 {"body_sha": "028f51c904ede617701fe44afefa267fda656c9b0f41efb4ad805819109fa218", "commit": "a1a343605f9dbb2b4eb4c3a244cc7c3c05e195a0", "dispatch": "ses_wf502highebodych315refere44db7fc97735", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r15-9080d1f5/artifact/body-ch34-fe45edea.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r15-9080d1f5/reference.prompt.md": 1.0}, "role": "reference", "round": "r15", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §3.3 — 「L7 检查这一等式（§5.2）」在 §5.2 的 L7 行读不到：该行只写「落在末段内」，没有 `kernel_boot_stack_top == __bss_end`。最小修法：在 §5.2 的 L7 行补上该等式，或把 §3.3 的指针改为 check-layout.sh 的 L7 实现。
- [P3] §4.3 — Step 2b 的 `switch_address_space`/`use_high_mmio_window`/`MMIO_VA_BASE` 与末段的 `PteChannel` 都只出现一次、无锚点或定义，参考读者跳不到源码。最小修法：各补一个锚点（或在括注里说明所属模块），`PteChannel` 加一句变体说明。

## Verdicts
- §3 OK — 对照 outline-ch34:§本质 / 大纲原则、code:§Ch3. 决策清单
- §3.0 OK — 对照 outline-ch34:§构件声明、§3
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F1
- §3.2 OK — 对照 outline-ch34:§3.2、fact:fact#F4
- §3.3 OK — 对照 outline-ch34:§3.3、fact:fact#F1
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 对照 outline-ch34:§3.5、fact:fact#F1
- §3.6 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.7 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch4. 衔接声明
- §3.8 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch4. 衔接声明
- §失败现场： OK — 对照 outline-ch34:§构件声明、§3
- §小结 OK — 对照 outline-ch34:§构件声明、§3
- §术语 OK — 对照 outline-ch34:§构件声明、§3
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明
- §4.0 OK — 对照 outline-ch34:§构件声明、§4
- §4.1 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F1
- §4.2 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4
- §4.3 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量
- §4.4 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch4. 衔接声明
- §4.5 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、code:§Ch4. 衔接声明
- §4.6 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F3
- §小结 OK — 对照 outline-ch34:§构件声明、§4
- §术语 OK — 对照 outline-ch34:§构件声明、§4

## Probes
- 缺数字: §3.0 缩写表未收 Step 1–4 与 direct leg/resume leg；它们在 §3.1、§3.4 先用，定义要到 §3.6/§4.3/§4.4 才能对上。
- 结构判定: §3/§4 的 §N.M 层级与大纲分组一致，章末小结与术语可作回查入口。

SUBAGENT WORK END
