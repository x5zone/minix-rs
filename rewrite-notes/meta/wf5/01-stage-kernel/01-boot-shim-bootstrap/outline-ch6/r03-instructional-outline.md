<!-- wf5 {"body_sha": "4158075d69490dd4bbf02839c1017198db82105e3d394328f321f3dcc72936e0", "commit": "780736e33b44dfe02ee7d3f731881af6f4e639b6", "dispatch": "ses_wf501bootoutline03instru0df8f7499d69", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch6/r03-f6c39266/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r03", "rules": "cfea16e1578182cf", "unit": "outline-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings

- [P2] §6.2 — 讲什么承诺「逐条给消息、触发点、对应不变量与交接前后位置」，但 ② U-Boot shim panic 与 ③ kernel-image panic 都没有不变量归因，① 也只给了一个例子，学会什么却要求读者判定「由哪条不变量拒绝」 — 为 ②③ 各补一条不变量归因（或写明这两条按阶段/位置归因、不按不变量），并同步学会什么。 — 依据: §6.2, §本质 / 大纲原则
- [P3] §6.2 — 教学要点写「三条入口」，与讲什么列出的「四条 panic 入口」不一致，② U-Boot shim panic 会被漏讲 — 改为「四条入口」，并按 ①–④ 给出各自判据。
- [P3] §6.4 — 讲什么开头承诺每条命令写清「退出状态」，实际只有第一层五条脚本给了 0/1/2，第二层裸 QEMU 与第三层 GDB 没有退出或终止语义，C1.5 的「可复现」在这两层少一条 — 为两层各写终止条件与退出状态（或把承诺限定为「脚本层写退出状态，QEMU/GDB 层写终止条件」）。
- [P3] §6.4 — 代码锚点只列 prepare_and_enter_kernel_image 与 boot_stage，没有指向本节真正给出的命令载体（os/qemu-tests 的五个脚本）和三个 GDB 断点符号，读者要自己去找脚本 — 补五个脚本路径与 kernel::rust_image_main / minix_kernel::arch_boot / minix_kernel::arch_boot_resume_high_half 的锚点。
- [P3] §6.5 — 构件声明与讲什么都把「现象→小节路由表」定为章末必须带走的东西，但学会什么只写识别两类反例与边界，没有把路由表写成可检验的掌握结果 — 在学会什么里补「能把一个现象路由到 §6.1–§6.5 中的对应小节」。

## Verdicts

- §01-boot-shim-bootstrap — Ch6 大纲 OK — 对照 §本质 / 大纲原则、§构件声明、§审查：五节顺序、章末路由表与三架构行齐备
- §本质 / 大纲原则 OK — 对照 §01-boot-shim-bootstrap — Ch6 大纲：按现象查、命令要说出证明边界的读法可指导全章
- §构件声明 OK — 对照 §Ch6 大纲、§6.5：章首角色、小结理由、术语候选、失败对照四项齐全；失败对照「无」符合只允许 Ch3 的约定
- §Ch6 大纲 OK — 对照 §6.1–§6.5：章节容器自身无独立问题，节序与依赖边成立
- §6.1 OK — 对照 code:§Ch4. 衔接声明、§6.2：EBS 分界先于路标表，raw_serial/raw_serial_line 先于 panic 路径
- §6.2 OPEN — 依据: §6.2, §本质 / 大纲原则
- §6.3 OK — 对照 code:§Ch2. 四条不变量、§6.2：D-I 编号独立说明与三类现象映射在位，C 原作两行只作对照
- §6.4 RESOLVED — F-8d678b99dfe5 — "脚本退出码 0 为通过、1 为失败、2 为 SKIP"
- §6.5 OK — 对照 §6.1、§6.2、§6.4：反例回指各节，路由表收束现象域，不重开 Ch3
- §审查 OK — 对照 §01-boot-shim-bootstrap — Ch6 大纲：三架构行含 §6.1/§6.4 与「实现各异、语义同一」，3/3 与 HARD-REJECTIONS 条件在位

## Probes

- 前置缺口: 无；八份必读（任务说明、brief、L0、outline-review、style、Ch6 大纲、design.v4、fact）均读到末尾
- 结构判定: 最强结构风险是 §6.2 的 panic 入口不变量归因不完整与 §6.4 命令层退出状态只覆盖脚本层；整体仍成立，因为 §6.1→§6.2→§6.3→§6.4→§6.5 依赖边全部前向，每节有可检查问法、具体例子、失败形态与边界，未触发 H1–H3
- 回读: §6.4 退出码已统一为 0/1/2，与 §6.5「把 SKIP 当失败」的反例不再冲突

SUBAGENT WORK END
