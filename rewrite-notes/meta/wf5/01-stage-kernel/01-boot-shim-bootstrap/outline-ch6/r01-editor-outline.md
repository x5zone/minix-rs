<!-- wf5 {"body_sha": "926277749a3bf29d5dd5f828d35d194ab439d4dc86ce4bd8ddd271f3031948b4", "commit": "7c620704f9a4c1a776e7945efd6b70eebff1b0a8", "dispatch": "ses_wf501bootoutline01editor240c57159f3a", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch6/r01-17e2e1a1/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r01", "rules": "cfea16e1578182cf", "unit": "outline-ch6", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P1] §6.1 — 锚点不成立（H2）：`minix3/minix/kernel/main.c:cstart` 不支持「先确认分界再谈其它诊断」，因为 cstart 是交接完成后的 C 内核初始化，而 EBS 分界发生在 UEFI 发送侧的 `pair_and_classify`（设计 Ch4 明说 U-Boot shim 通路无 EBS），C 侧没有 EBS。 — 最小修法：把锚点换成 `os/boot-shim/src/ebs_pair.rs:pair_and_classify`；若本节改讲阶段路标，则锚 `os/kernel/src/lib.rs:boot_stage`，把 EBS 分界另立一节。 — 依据: §6.1, code:§Ch4. 衔接声明, fact:fact#F3
- [P2] §6.1 — 「讲什么」不可执行：「两种裸串口写法」没有指名（boot-shim 的 raw_serial / raw_serial_line，或三架构各自的串口实现都可能），且 EBS 只在 UEFI 路径存在（U-Boot shim 与直核面无 EBS）却被当成统一分界。 — 最小修法：写明两种写法各是什么、共同语义是什么，并补一句「有 EBS 的路径以 EBS 为分界，无 EBS 的路径以进入内核镜像为分界」。 — 依据: §6.1, §本质 / 大纲原则, fact:fact#F2
- [P2] §6.2 — 教学要点不可执行：「哪一路 panic」没有列出要比较的入口，「给现象，不给堆栈流水账」只是禁止项，没有给「能定位到交接」的判据。 — 最小修法：列出两三条入口（如 boot-shim 的 panic hook 与 kmain 入口校验），并给判据（消息是否带阶段名、不变量、期望值与实际值）。 — 依据: §6.2, §本质 / 大纲原则
- [P2] §6.4 — 缺「环境」，不满足本单元 C1.5 的「命令/环境/预期可复现」：本节只列命令、预期输出、能证明/不能证明，而章末三架构声明又说本节命令按各自固件路径不同，读者不知道命令在哪个架构、哪条启动路径、什么构建与串口下跑。 — 最小修法：讲什么改为「环境（架构与启动路径、构建方式、串口）、命令、预期输出、能证明/不能证明」，教学要点加「每条命令先写环境，再写预期」。 — 依据: §6.4, §Ch6 大纲
- [P2] §6.5 — 概念未讲先用：「把 SKIP 当失败」里的 SKIP 是全篇第一次出现，术语候选没有它，§6.4 也没给退出码语义，锚点 `os/libs/minix-boot/src/kernel_info.rs:KernelInfo` 同样不体现 SKIP。 — 最小修法：在 §6.4 先写清 qemu 脚本 0/1/2 = PASS/FAIL/SKIP（SKIP = 前置条件缺失），§6.5 只做反例；或把这条反例移到 §6.4。 — 依据: §6.5, §6.4

## Verdicts
- §01-boot-shim-bootstrap — Ch6 大纲 OK — §Ch6 大纲, §审查
- §本质 / 大纲原则 OK — §Ch6 大纲, §6.1
- §构件声明 OK — §Ch6 大纲, §6.5
- §Ch6 大纲 OK — §6.1, §6.4, code:§Ch4. 衔接声明
- §6.1 OPEN — 依据: §6.1, code:§Ch4. 衔接声明, fact:fact#F3
- §6.2 OPEN — 依据: §6.2, §本质 / 大纲原则
- §6.3 OK — §6.3, code:§Ch2. 四条不变量
- §6.4 OPEN — 依据: §6.4, §Ch6 大纲
- §6.5 OPEN — 依据: §6.5, §6.4
- §审查 OK — §Ch6 大纲

## Probes
- 结构冗余: §6.2/§6.4 同锚 kmain、§6.3/§6.5 同锚 KernelInfo，5 节 3 个唯一锚点（唯一率 0.60 正好压线）；两组的正文分工尚能区分，但 §6.5 写作时应引用 §6.3 已给的判据，不再重讲四条不变量。
- 结构判定: 五节顺序「分界→panic→失败模式→命令→反例」是先定位、再归因、再复现、后设边界，顺序成立；最强结构风险集中在 §6.1 的锚点与跨路径分界，已写成 finding。
- 小结: 「不需要」的理由可核对（本章是路由表），但若正文只做索引，读者带不走方法；章末若写成三句话「现象→判据→归因」，应回来把小结改成「需要」。

SUBAGENT WORK END
