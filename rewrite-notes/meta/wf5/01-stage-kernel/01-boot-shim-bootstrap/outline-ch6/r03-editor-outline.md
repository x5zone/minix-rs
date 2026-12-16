<!-- wf5 {"body_sha": "7b4f1bbd3797be23fe8044243938698c68f13f3ea5cc25563e40b62d772c5d63", "commit": "780736e33b44dfe02ee7d3f731881af6f4e639b6", "dispatch": "ses_wf501bootoutline03editor767b2203a730", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch6/r03-f6c39266/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r03", "rules": "cfea16e1578182cf", "unit": "outline-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §6.4 — 命令、环境、预期没有逐条成套：全局环境前提写「riscv 用 U-Boot」，但五条脚本里的 `test-kernel-image-riscv64-bootface.sh` 走 OpenSBI `-bios default` + `-kernel`（前置件是 dtc/fdtput），预期输出说五条脚本都含 `TEST_RESULT: PASS/FAIL`，而 `test-riscv64-uboot-shim.sh` 只打印 `RESULT: PASS`/`FAIL:`，第二、三层也没有退出状态。 — 按命令逐条列前置件、预期标签与退出状态，或把总承诺收窄为只对第一层的脚本成立并单独写直核脚本的环境。 — 依据: §6.1, §6.4
- [P3] §6.2 — 讲什么写「四条 panic 入口」并列出 ①–④，教学要点却写「先给三条入口的消息形态与判据」，数目不一致。 — 把教学要点改成四条，或说明三条与第四条的分组依据。 — 依据: §6.2

## Verdicts
- §01-boot-shim-bootstrap — Ch6 大纲 OK — §本质 / 大纲原则, §审查
- §本质 / 大纲原则 OK — §01-boot-shim-bootstrap — Ch6 大纲, §Ch6 大纲
- §构件声明 OK — §本质 / 大纲原则, §6.5
- §Ch6 大纲 OK — §6.1, §6.2, §6.3, §6.4, §6.5, §审查
- §6.1 OK — §构件声明, code:§Ch4. 衔接声明, fact:fact#F1
- §6.2 OK — §6.3, code:§Ch2. 四条不变量
- §6.3 OK — §6.2, code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §6.4 OPEN — 依据: §6.1, §6.4
- §6.5 OK — §6.1, §6.2, §6.4
- §审查 OK — §Ch6 大纲, §6.4

## Probes
- 结构冗余: §6.5 把 §6.1 的失败形态（把 `step1+2` 或 `kernel:` 前缀当成已进入独立镜像）和 §6.4 的 SKIP 语义又列了一遍，而本节教学要点自称「与 §6.1/§6.2 回指，不重复」。
- 最强结构风险: §6.1 一节同时承担 EBS 分界、两种裸串口写法与里程碑表，正文容易滑成手册；仍成立的理由是三者都服务于「读一段串口日志」这一件事，教学要点按阶段组织路标并逐行标出不能证明什么，能收在同一条主线上。

SUBAGENT WORK END
