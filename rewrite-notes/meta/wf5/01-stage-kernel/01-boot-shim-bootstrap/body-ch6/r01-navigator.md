<!-- wf5 {"body_sha": "be4723c68fe3acc415457a817a6943c86a2a680a7d26a5c8a6431ebeea066895", "commit": "e5ec4ce0aa0cde16547917637aed389e92f04c30", "dispatch": "ses_wf501bootbodych601naviga503b36910789", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r01-da942aac/artifact/body-ch6-e3300315.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r01-da942aac/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings

- [P2] §6.1 — 里程碑表「位置」列无法按统一方式跳转：同一列混用裸符号名（`uefi_helpers.rs:prepare_and_enter_kernel_image`）、部分路径、带手写行号的路径文本（`[os/boot-shim/src/ebs_pair.rs:219–221](os/boot-shim/src/ebs_pair.rs)`）与符号链接，同一文件有多种写法。 — 统一为 `[symbol](path)`，行号交给工具派生，同一文件只用一种写法。 — 依据: §6.1
- [P3] §6.1 — 表行「两个 bootface 的 `normalize_param_buf` 调用点」首次使用 bootface，而全章其余处称「直核面」，解释只在 §6.4 的注释里出现。 — 首次出现处加括注（直核自引导入口）或直接改用「直核面」。 — 依据: §6.1
- [P3] §6.4 — 「smode `uboot.elf`」中的 smode 未解释，读者无法判断它指什么。 — 括注为 S 模式 U-Boot 的 uboot.elf，或改用脚本里的实际变量名。 — 依据: §6.4
- [P3] §6 — 章首只承诺「每段有对应的检查点」，按现象进入的读者要读完全章才知道路由表在 §6.5 小结。 — 章首补一句「现象→小节路由表见 §6.5 小结」。 — 依据: §6, outline-ch6:§构件声明

## Verdicts

- §6 OK — 对照 §6. 诊断, outline-ch6:§构件声明
- §6.1 OPEN — 依据: §6.1, outline-ch6:§6.1
- §6.2 OK — 对照 §6.2, outline-ch6:§6.2
- §6.3 OK — 对照 §6.3, outline-ch6:§6.3
- §6.4 OK — 对照 §6.4, outline-ch6:§6.4
- §6.5 OK — 对照 §6.5, outline-ch6:§6.5

## Probes

- 跳读点: §6.1 后半（阶段标签对照、复算命令、删行反事实、`step1+2` 边界）彼此独立，可按需单读；§6.2–§6.5 各自成节，顺序可跳。
- 结构判定: 标题层级 H1×1、H2×1、H3×5；§6.1–§6.5 与大纲五节一一对应，章末路由表五行覆盖全部小节。
- 孤儿概念: bootface、smode 未在本章定义（已另写 finding）；建根、直核面可由上下文推出。
- 回读: §6.1 末段三档读法与 §6.3「发送侧走完、接收端未起」行互指一致，未发现矛盾指路。

SUBAGENT WORK END
