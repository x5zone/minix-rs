<!-- wf5 {"body_sha": "d10bde3e8bfa1d52e6858efdcc08c8610a61e703753fc3207aeb5aab01e91675", "commit": "e5ec4ce0aa0cde16547917637aed389e92f04c30", "dispatch": "ses_wf501bootbodych601referec98606e8a171", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r01-da942aac/artifact/body-ch6-e3300315.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch6/r01-da942aac/reference.prompt.md": 1.0}, "role": "reference", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch6": "e9c516183e2699e76f23b95258d81cef670cb80b9ca9778c6693f3303279a32a"}} -->
## Findings
- [P2] §6.1 — 路标清单不一致：两表对 `param_buf`、`v0–v4`、`entering scheduler` 的路径/阶段说法不同，且缺 §6.4 六标记门的 `uboot leg enter` 等三行；修法：以第二表为唯一清单、第一表改引用并补行。依据: §6.1, outline-ch6:§6.1
- [P2] §6.1 — 位置列混用裸 `file.rs:fn`、可见行号链接、`同上`、无锚点调用点，无法直接跳转；修法：统一 `[symbol](path)`、去手写行号、`同上` 写全。依据: §6.1
- [P2] §6.2 — 四条 panic 入口无索引：① 未编号且未写交接前后与不变量，②③④ 挤一段；修法：加四行表（入口/消息/触发点/交接前后/不变量）。依据: §6.2, outline-ch6:§6.2
- [P2] §6.3 — D-I1–D-I4 作检索键却未定义（D-I1 只出现一次），且 §1.2 的 I1–I4 编号不同；修法：映射段前加四行定义表并给书内指针。依据: §6.3, outline-ch6:§6.3
- [P2] §6.4 — 五脚本的前置件、标签、退出码、判据挤在长约千字的一段，围栏命令无逐条状态；修法：五脚本一表，围栏每条标状态。依据: §6.4, outline-ch6:§6.4
- [P3] §6.4 — 「关键行清单见本节正文」自指循环；修法：改指上方围栏注释与 §5.4。依据: §6.4
- [P3] §6.5 — panic 重入反例重复 §6.2 的机制解释，两处并存易漂移；修法：只留「可重入」判据并回指 §6.2。依据: §6.5, outline-ch6:§6.5

## Verdicts
- §6 OK — §6, outline-ch6:§构件声明
- §6.1 OPEN — 依据: §6.1, outline-ch6:§6.1
- §6.2 OPEN — 依据: §6.2, outline-ch6:§6.2
- §6.3 OPEN — 依据: §6.3, outline-ch6:§6.3
- §6.4 OPEN — 依据: §6.4, outline-ch6:§6.4
- §6.5 OK — §6.5, outline-ch6:§6.5

## Probes
- 缺数字: §6.3 / os/kernel/src/lib.rs:store_kernel_info — 「落盘六块完整」未列六块名称，现场无法逐块核对。
- 回读: §6.1 需回读 §4.8（DM 定义）与 §5.5（诊断边界）；§6.3 需回读 Ch3（D-I 定义）才能与 §1.2 的 I1–I4 分开。

SUBAGENT WORK END
