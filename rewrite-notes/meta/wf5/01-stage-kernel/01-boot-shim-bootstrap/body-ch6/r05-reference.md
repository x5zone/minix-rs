<!-- wf5 {"body_sha": "fb0ea8676f5b569c606b1cbffae647f4319edc96ddd3a217a667adbd3065ac1f", "commit": "3dd14d16af90f7a2c9c68a5d04ee07543d1e6fad", "dispatch": "ses_wf501bootbodych605refere0d31c8d8c5a7", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r05-91b30792/artifact/body-ch6-345ed431.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r05-91b30792/reference.prompt.md": 1.0}, "role": "reference", "round": "r05", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P3] §6.1 — 「两个直核面」在首段与里程碑表适用路径列反复出现，却始终没有点明是哪两个架构，读者在 §6.1 内无法判断自己的平台是否属于该集合（要到 §6.4 才能拼出 aarch64 与 riscv64 bootface）。最小修法：首次出现处括注「（aarch64 与 riscv64 bootface）」。依据: code:§Ch1. 核心抽象
- [P3] §6.1 — 里程碑清单没有声明行序，同一阶段的行也不相邻（`kernel: step2c device window empty (skip)` 夹在两条 `step4` 行之间），按阶段线性查找要来回跳。最小修法：表前加一句行序说明（按路径分组、组内按执行先后），或把同一路径的行排在一起。依据: outline-ch6:§6.1
- [P3] §6.3 — 「再按 §6.4 第三层在 `enter_kernel_image_v1` 或接收侧委托链下断点」落空：§6.4 第三层的 GDB 围栏只列了 `kernel::rust_image_main`、`minix_kernel::arch_boot`、`minix_kernel::arch_boot_resume_high_half` 三个断点，没有 `enter_kernel_image_v1`。最小修法：在 §6.4 第三层补该断点，或把本行改指已列出的断点。依据: outline-ch6:§6.4

## Verdicts
- §6 OK — 对照 outline-ch6:§01-boot-shim-bootstrap 与 §6.5 路由表：章首是使用说明而非顺序导览，现象到小节的路由在章末闭合。
- §6.1 OK — 对照 outline-ch6:§6.1（阶段表、逐行适用路径、三架构裸串口、三档停点）：结构齐全；两条 P3 已记录，不阻断。
- §6.2 OK — 对照 outline-ch6:§6.2（四条 panic 入口、固定缓冲、裸串口、诊断钩子分两侧）：结构齐全，无新问题。
- §6.3 OK — 对照 outline-ch6:§6.3（D-I1–D-I4 映射、C 原作两行只作对照、失败表三列）：映射与表齐全；一条指路 P3 已记录。
- §6.4 OK — 对照 outline-ch6:§6.4（三层命令、五条脚本、前置件/判定标签/退出码表）：三层与五脚本齐，退出码适用范围已声明；无新问题。
- §6.5 OK — 对照 outline-ch6:§6.5（两类反例、边界、现象路由表）：反例与路由表齐，未重开设计失败对照；无新问题。

## Probes
- 缺数字: §6.1 判读摘要（5 行）与里程碑清单（21 行）之间没有共同的行号或阶段编号，随机查到一条路标要在两张表之间往返对照。
- 结构判定: 五节都可从 §6.5 路由表两步内到达；§6.4 是第一层命令的唯一入口，其余小节各有速查表或围栏兜底。

SUBAGENT WORK END
