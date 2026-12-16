<!-- wf5 {"body_sha": "d140bb817b7a2c7b31dbd7af2d60a0a42434cec30cd544cf7bd5228dfa2ed018", "commit": "4ca97762f3dcc77cdefcd76b268a23222c913636", "dispatch": "ses_wf501bootbodych602beginn48560dfd3ecc", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r02-b10501fc/artifact/body-ch6-3ebf1891.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r02-b10501fc/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r02", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P3] §6.1 — 「因此里程碑输出分两段」没有说按什么分段；若指 EBS 前后，则只对 UEFI 路径成立，U-Boot shim 与两个直核面只有裸串口一段。最小修法：写明分段依据与适用范围（如「UEFI 路径的里程碑输出因此分两段；其余路径只有一段」）。
- [P3] §6.3 — 「页表切换后取指故障」一行只给了 x86 的 `CR2` 与 riscv 的 `EPC`，aarch64 读者不知道该看哪个寄存器。最小修法：补上 aarch64 的 `FAR_EL1`（故障地址）/ `ELR_EL1`（异常 PC）。
- [P3] §6.4 — 裸 QEMU 命令 `-kernel bios-or-image.elf` 的文件名同时暗示固件与镜像，而同一行已固定 `-bios default`，这个参数只能放内核镜像，初学者不知道该准备哪个文件。最小修法：改名 `image.elf`（与第二、三层一致），或在注释里写明这里放内核镜像。

## Verdicts
- §6 OK — 对照 outline-ch6:§本质 / 大纲原则、outline-ch6:§构件声明
- §6.2 OK — 对照 outline-ch6:§6.2、code:§Ch2. 四条不变量
- §6.3 OK — 对照 outline-ch6:§6.3、code:§Ch2. 四条不变量
- §6.4 OK — 对照 outline-ch6:§6.4
- §6.5 OK — 对照 outline-ch6:§6.5
- §6.1 RESOLVED — F-9a0eb6cd84b6 — "[switch_to_user](os/kernel/src/lib.rs)"
- §6.1 RESOLVED — F-bd2ca0f3cb51 — "交接 v1 路径上，这组打印**两次**"

## Probes
- 未读懂处: 无阻断卡点——§6–§6.5 可一遍跟读；三处措辞/指路问题已列成 [P3]。
- 结构判定: 章首使用说明、§6.1 里程碑表、§6.5 路由表齐备，符合 Ch6 诊断章的角色。

SUBAGENT WORK END
