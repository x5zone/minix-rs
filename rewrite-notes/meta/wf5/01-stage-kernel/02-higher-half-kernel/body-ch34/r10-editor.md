<!-- wf5 {"body_sha": "89a4e6dbd89e443442122eb4ca646955468f806c30b065b7c527edd8d641ae0b", "commit": "666e363d96b1460afcddf59f5007173c80f6ef71", "dispatch": "ses_wf502highebodych310editor389651982626", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r10-dc36bde2/artifact/body-ch34-6d750c38.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r10-dc36bde2/editor.prompt.md": 1.0}, "role": "editor", "round": "r10", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §3.7 — Safety 表后一段把第 4 行「栈顶 16 字节对齐」的断言分工几乎原样重说（`boot_validate_and_prepare` 断言、QEMU 载体 `kmain_verify` 查入口 SP、实现不本地断言），新信息只有「栈顶来源唯一」。最小修法：删去重复的分工半句，只留派生来源唯一的理由。依据: outline-ch34:§Ch3 大纲（Rust 设计决策）
- [P3] §4.3 — 同一组恒等设备窗口清单（`identity_device_windows()`；riscv64 即 PLIC+UART 整表）在「设备窗口」「分片」「Step 2c」三条里各讲一遍，第三次出现时读者要回读确认是不是同一件事。最小修法：只在第一条给清单，后两条改为回指。依据: outline-ch34:§4.3/4.4 建根与成对跳转
- [P3] §4.5 — 「入口寄存器约定见 01 篇的 4.1 节」在 §4.5.1 出现四次（同一段内两次），每次都要求读者回跳。最小修法：本节只保留一处指路，其余括注删去。依据: outline-ch34:§4.5/4.6 完整路径与 C 对照

## Verdicts
- §3 OK — outline-ch34:§本质 / 大纲原则, code:§Ch3. 决策清单
- §3.0 OK — outline-ch34:§本质 / 大纲原则
- §3.1 OK — outline-ch34:§3.1, fact:fact#F1
- §3.2 OK — outline-ch34:§3.2, code:§Ch1. 核心抽象
- §3.3 OK — outline-ch34:§3.3, fact:fact#F3
- §3.4 OK — outline-ch34:§3.4, code:§Ch2. 四条不变量
- §3.5 OK — outline-ch34:§3.5, fact:fact#F2
- §3.6 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.7 OK — outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.8 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — outline-ch34:§构件声明
- §小结 OK — outline-ch34:§构件声明
- §术语 OK — outline-ch34:§构件声明
- §4 OK — outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — outline-ch34:§构件声明
- §4.1 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, code:§Ch4. 衔接声明
- §4.3 OK — outline-ch34:§4.3/4.4 建根与成对跳转
- §4.4 OK — outline-ch34:§4.3/4.4 建根与成对跳转
- §4.5 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F3
- §小结 OK — outline-ch34:§构件声明
- §术语 OK — outline-ch34:§构件声明

## Probes
- 可删句: §3.7 表后「`boot_validate_and_prepare` 的断言覆盖…两处职责不同」的后半句，断言分工已在表第 4 行给出。
- 结构判定: Ch3 按设计取舍组织（每节一个决策、否决理由与失败形态），Ch4 按调用顺序组织（装载→建根→换栈跳转→C 对照）；两章没有互相强加构件。
- 回读: §4.5.1 讲协议段、收敛点与寄存器的长段一次读不完，回读了两次。

SUBAGENT WORK END
