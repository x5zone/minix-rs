<!-- wf5 {"body_sha": "1d6312bb675e04961bde5ca924f1fa4e64c62b483adf56b8d34ba301592e51d7", "commit": "4ca97762f3dcc77cdefcd76b268a23222c913636", "dispatch": "ses_wf501bootbodych602refere28ae4cd3854d", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r02-b10501fc/artifact/body-ch6-3ebf1891.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r02-b10501fc/reference.prompt.md": 1.0}, "role": "reference", "round": "r02", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P2] §6.3 — 失败模式表「触发点」列不能按符号跳转：`loader.rs:load_boot_modules_into` 不是仓库根相对路径（锚点解析不到），`FileLoader::read_required`、`BootAlloc::alloc` 等也没有锚点。最小修法：统一写成 `[symbol](path)`。依据: outline-ch6:§6.3
- [P2] §6.4 — 命令元数据不成套：全节没有集中的环境前提（宿主 Linux、已构建的 kernel.elf/disk.img/测试内核），第二、三层与裸 QEMU 命令也没有退出状态或预期输出。最小修法：围栏前加环境前提段并指向 §7.4 的构建入口，非脚本命令各补一行期望。依据: outline-ch6:§6.4
- [P3] §6.4 — 「真机门链五条，成员与判据见 §5.4」跳过去只覆盖四条：§5.4 的三类门表没有 test-kernel-image-riscv64-bootface.sh，且 ① 是整个 run_all.sh 矩阵而非一条脚本。最小修法：在 §5.4 补第五条，或在此逐条自给。依据: outline-ch6:§6.4
- [P3] §6.1 — 「见 §5.5 的已知诊断边界」落空：§5.5 并无该记录。最小修法：删去指针，或先把该边界登记进 §5.5 再指。依据: outline-ch6:§6.1

## Verdicts
- §6 OK — 对照: outline-ch6:§Ch6 大纲、§6
- §6.1 RESOLVED — F-d24243ca44ae — "判读摘要（路径与更完整的逐行清单以下方的里程碑表为唯一清单）"
- §6.2 OK — 对照: outline-ch6:§6.2、code:§Ch2. 四条不变量
- §6.3 OPEN — 依据: outline-ch6:§6.3
- §6.4 RESOLVED — F-7f25b7f59d72 — "| 脚本 | 前置件 | 判定标签 | 退出状态 |"
- §6.4 OPEN — 依据: outline-ch6:§6.4
- §6.5 OK — 对照: outline-ch6:§6.5、§6

## Probes
- 缺数字: §6.4 — 五条脚本各自的日志文件名/路径未列，正文只说会写入日志文件，事后找日志得读脚本。
- 回读: §6.1 的「阶段标签对照」要与里程碑表来回对照，才能判断 step0 与第二组 v0 的归属。

SUBAGENT WORK END
