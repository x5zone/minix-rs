<!-- wf5 {"body_sha": "433bd50647112a46bdba292715f6f61066178bf9f49733a2e7682b9eb27e6f14", "commit": "0e33f54a476104a6f71822e9359ad0a1898276ad", "dispatch": "ses_wf502highebodych319refere1a5abe94fdc2", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r19-aff41085/artifact/body-ch34-bf45d29b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r19-aff41085/reference.prompt.md": 1.0}, "role": "reference", "round": "r19", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §3.1 — 「三套分类不是同一件事，后面的表按这张登记表换算」里的「三套分类」没有点名是哪三套，「这张登记表」在上文也没有先行词（此前没有出现任何表）。 — 改为「链接形态、装载路径与执行视图是三套不同的分类，下表逐行对应：」。 — 依据: §3.1, outline-ch34:§3.1
- [P3] §3.1 — 「进入/执行视图」一列混用「高半视图」「物理视图」「低地址视图」「低地址进入、物理视图」四种写法，且两基址相等的载体在第 4 行记「物理视图」、第 6 行记「低地址视图」，读者分不清两者是同一状态还是两类状态。 — 列前给一句定义（或把两基址相等的行统一成同一个词）。 — 依据: §3.1
- [P3] §4.1 — 「三式都让所有段的平移量相等」实际只出现两种 `AT` 表达式（aarch64 与 riscv64 共用一种），按「式」数读者会对不上第三式。 — 改为「两种写法（三份脚本）都让所有段的平移量相等」。 — 依据: §4.1, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放

## Verdicts
- §3 OK — §3, outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.0 OK — §3, outline-ch34:§本质 / 大纲原则
- §3.1 OK — §3.1, outline-ch34:§3.1
- §3.2 OK — §3.2, outline-ch34:§3.2
- §3.3 OK — §3.3, outline-ch34:§3.3
- §3.4 OK — §3.4, outline-ch34:§3.4
- §3.5 OK — §3.5, outline-ch34:§3.5
- §3.6 OK — §3.6, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.7 OK — §3.7, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.8 OK — §3.8, outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — §失败现场：, outline-ch34:§构件声明
- §小结 OK — §小结, outline-ch34:§构件声明
- §术语 OK — §术语, outline-ch34:§构件声明
- §4 OK — §4, outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.0 OK — §4, outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — §4.1, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OK — §4.2, outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.3 OK — §4.3, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.4 OK — §4.4, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.5 OK — §4.5, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — §4.6, outline-ch34:§4.5/4.6 完整路径与 C 对照
- §小结 OK — §小结, outline-ch34:§Ch4 大纲（实现详解）
- §术语 OK — §术语, outline-ch34:§Ch4 大纲（实现详解）

## Probes
- 缺数字: §4.3 引导期页表分配预算段「实际只需几张中层表」没给数，读者无法判断 1024（UEFI/U-Boot）与 256（直核）的余量。
- 回读: §4.5.1 的 BootHandoffV1、RamAuthority 与 LMA/VMA 要先回 §3.0 的缩写表；Ch4 自身没有速查表。

SUBAGENT WORK END
