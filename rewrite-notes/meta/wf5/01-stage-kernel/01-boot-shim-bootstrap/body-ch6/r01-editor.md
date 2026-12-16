<!-- wf5 {"body_sha": "3266f524725aabc78f70b02e0b4925fb1d512380fb3ed4f5fd278f552540eb33", "commit": "e5ec4ce0aa0cde16547917637aed389e92f04c30", "dispatch": "ses_wf501bootbodych601editor475bdd258588", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r01-da942aac/artifact/body-ch6-e3300315.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r01-da942aac/editor.prompt.md": 1.0}, "role": "editor", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P1] §6.1 — 里程碑表直接手写行号且三处已失准：`ebs_pair.rs:219–221` 实为 220–222、`uefi_helpers.rs:1251–1256` 实为 1211–1217（该段是 `exit_boot_services` 而非 arena 打印）、`lib.rs:5238` 实为 5242，另有 `[boot_validate_and_prepare](<os/kernel/src/lib.rs:fn boot_validate_and_prepare>)` 非正典锚点形 — 链接统一改回 `[symbol](path)` 并删去手写行号，同表位置列的裸文件名一并规范化 — 依据: §6.1, outline-ch6:§6.1
- [P2] §6.3 — 表内交叉引用 `§4.2.2` 在本篇不存在，描述符分类小节现为 §4.2.1 — 改为 `§4.2.1/§4.4` — 依据: §6.3, outline-ch6:§6.3
- [P3] §6.3 — 「不再静默落到无映射区」带改动史语气 — 改为现状描述，如「以可读消息 fail-closed，不落无映射区」 — 依据: §6.3, outline-ch6:§6.3
- [P3] §6.4 — 注释「（不再回打尾部 20 行）」是脚本改动史而非诊断信息 — 删去括注或改成「不回打尾部 20 行」 — 依据: §6.4, outline-ch6:§6.4

## Verdicts
- §6 OK — 对照 §6, §6.1
- §6.1 OPEN — 依据: §6.1, outline-ch6:§6.1
- §6.2 OK — 对照 §6.2, outline-ch6:§6.2
- §6.3 OPEN — 依据: §6.3, outline-ch6:§6.3
- §6.4 OK — 对照 §6.4, outline-ch6:§6.4
- §6.5 OK — 对照 §6.5, outline-ch6:§6.5

## Probes
- 结构判定: 章首段为现象出发的使用说明，§6.5 有现象→小节路由表，构件声明无失败对照，符合 Ch6 诊断章型。
- 可删句: §6.1 末第二段重复表与上一段已说明的 `step1+2` 非独立镜像信号，可压成一句回指。
- 回读: 读者可沿 §6.1–§6.4 从现象定位到日志、脚本与断点；仅 §6.1 表内失准行号与 §6.3 悬空节号打断跳转。
- 术语: EBS 由 ExitBootServices 首句点明，路标与 panic 路径由上下文可读，正文未命中禁用词。

SUBAGENT WORK END
