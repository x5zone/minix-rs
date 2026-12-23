<!-- wf5 {"body_sha": "f45cd21060c46eb6ae4f7c764e4802b3e45126a0830817f455c3047f9e99746b", "commit": "b7a851ceedad0e26e5ed62e3e4f786fac7202fca", "dispatch": "ses_wf502highebodych318refere41c58151ea7d", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r18-e7a5e0e3/artifact/body-ch34-bf45d29b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r18-e7a5e0e3/reference.prompt.md": 1.0}, "role": "reference", "round": "r18", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §3.0 — 缩写表只收 10 项，正文直接使用的 `J1–J4`（§4.6 的不变量列）、`DTB`、`RSDP`、`MADT` 都不在表里，本章切片也没有给出它们的含义或定义节，参考读者在 §4.3/§4.6 遇到时无处可查。 — 最小修法：缩写表补行（`J1–J4` 指四条不变量并指到定义它们的章节，`DTB` 设备树、`RSDP`/`MADT` 两张 ACPI 表），或在首次出现处展开一次。 — 依据: code:§Ch2. 四条不变量
- [P3] §4.5 — §4.5.1 的嵌套表用「Step 2 守卫走向」作列名，但没有指向守卫的定义；「相等即跳过」「走正常分支」对打开本节直接查表的读者不说明守卫是什么。 — 最小修法：表前加一句「Step 2 守卫见 §4.3」，或把列名写成「Step 2 守卫（§4.3）」。 — 依据: §4.3

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单, fact:pre
- §3.0 OK — outline-ch34:§Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:fact#F1
- §3.2 OK — outline-ch34:§3.2, fact:fact#F4
- §3.3 OK — outline-ch34:§3.3, code:§Ch3. 决策清单
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, fact:fact#F1
- §3.6 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.7 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §失败现场： OK — outline-ch34:§构件声明, fact:pre
- §小结 OK — outline-ch34:§构件声明
- §术语 OK — outline-ch34:§构件声明
- §4 OK — outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.0 OK — outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F1
- §4.2 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch4. 衔接声明
- §4.5 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照, code:§Ch4. 衔接声明
- §4.6 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F2, fact:fact#F3
- §小结 OK — outline-ch34:§构件声明
- §术语 OK — outline-ch34:§构件声明

## Probes
- 缺数字: §4.5.1 的复算命令只摘 riscv64 三个基址值；aarch64 的 `KERNEL_VIRT_BASE` 全章没有数值，参考读者只能自己跑 `grep` 才查得到。
- 回读: §4.5.1 嵌套表的「Step 2 守卫」要先回读 §4.3（守卫形式与 `AlreadyMapped` 吸收），§3.6 只给建表次序。
- 结构判定: 两章同构（导读 → 分节 → 失败现场/对照 → 小结 → 术语），参考读者可从 §3.0 与 §4.0 两页进入；§4.5.1 是唯一嵌在节内的二级表。

SUBAGENT WORK END
