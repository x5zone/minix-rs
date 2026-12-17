<!-- wf5 {"body_sha": "3f8bd65923ce68eaa591c8bec010ac2a326b0cc507b2fc6913c98ed8f415351a", "commit": "3dd14d16af90f7a2c9c68a5d04ee07543d1e6fad", "dispatch": "ses_wf501bootbodych605instru6dd755e8f255", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r05-91b30792/artifact/body-ch6-345ed431.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r05-91b30792/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r05", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P3] §6.1 — 里程碑表混用 `kernel:` 与 `kernel-image:` 两种前缀，本章未说明分工，§6.4 断点注释还把它们都归到 kernel-image 这个 bin。 — 表前补一行前缀对照，或统一前缀。 — 依据: outline-ch6:§6.1
- [P3] §6.3 — 失败表用 `Step 2b/2c` 与 `L3/L4/L5` 定位，但全章没有定义或回指。 — 首次出现处补括注，或指向定义它们的章节/脚本帮助。 — 依据: outline-ch6:§6.3
- [P3] §6.4 — 第三层要查 `KernelInfo` 字段与 `root_page`，GDB 围栏却只有断点和 `info registers`。 — 补 2–3 条 `p/x` 或 `x/` 示例，或写明字段所在的全局/结构路径。 — 依据: outline-ch6:§6.4

## Verdicts
- §6 OK — §6. 诊断, outline-ch6:§Ch6 大纲, outline-ch6:§构件声明, code:§Ch4. 衔接声明
- §6.1 OK — outline-ch6:§6.1, code:§Ch1. 核心抽象
- §6.2 OK — outline-ch6:§6.2, code:§Ch2. 四条不变量
- §6.3 OK — outline-ch6:§6.3, code:§Ch2. 四条不变量
- §6.4 OK — outline-ch6:§6.4, code:§Ch4. 衔接声明
- §6.5 OK — outline-ch6:§6.5, outline-ch6:§审查

## Probes
- 未落地前置: §6.4 第三层 — 断点列表同时给出 `arch_boot` 与 `arch_boot_resume_high_half`，读者要读到行尾注释才知道后者仅 aarch64、riscv 直核该保留哪一条。
- 结构判定: 章首使用说明 → §6.1 分界与路标 → §6.2 panic → §6.3 失败映射 → §6.4 命令 → §6.5 反例与路由表，从现象到手段单向推进，无倒置；构件声明的小结（路由表）与「无失败对照」边界都落地。
- 概念图: EBS 分界 → 两条通道 → 两种裸串口写法 → 里程碑清单 → 三档读法；panic 四条入口 → 诊断钩子两侧；现象 → D-I1–D-I4 → 失败表 → 三层命令 → 路由表，依赖单向无环。
- 工作记忆: 本章按现象查表设计，§6.1 的 `kernel: v0`–`v4` 行与 §6.3 的无声卡死行各是一整段机制说明塞在表单元里，适合按「输出」列检索而不适合顺序记忆。
- 回读: 从路由表「要选命令与预期输出」进 §6.4 能按三层找到对应围栏；第三层的架构分派要读两遍注释才能确定自己该用哪条断点。

SUBAGENT WORK END
