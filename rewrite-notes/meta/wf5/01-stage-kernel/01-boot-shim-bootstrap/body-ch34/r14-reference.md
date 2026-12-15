<!-- wf5 {"body_sha": "ee2ece23f2c700e96a5557c6463a4277494d7da0f7fb7dd9db31370e75298823", "commit": "b35ebc4b177db0132eeb40edd5cebbfa5c79076c", "dispatch": "ses_wf501bootbodych314refere5a3ea1245027", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r14-1df52b09/artifact/body-ch34-1ba5cf01.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r14-1df52b09/reference.prompt.md": 1.0}, "role": "reference", "round": "r14", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P3] §3.1 — §3.1.1 现状表在 `[02 篇](02-higher-half-kernel.md)` 链接后又重复了一遍同一路径文本。 — 删去反引号里的 `02-higher-half-kernel.md`。
- [P3] §3.2 — §3.2.1 的 `module_list` 行引用 `P-9`，而 `P-9` 全篇只此一处、没有定义。 — 改为直述「裁到最后一个 PT_LOAD 的文件尾」，或就地定义 `P-9`。 — 依据: outline-ch34:§3.2
- [P3] §3.3 — 「语义同一。。」连续两个句号。 — 删去一个。
- [P3] §3.3 — 引导词「投影前有三条判据」与内容不符：三条里两条讲的是投影之后的来源审计。 — 改为「投影与来源审计有三条判据」。
- [P3] §3.5 — §3.5.1 题注说 `report` 字段后有中文旁注，节选里并没有。 — 删去括注或补上旁注。

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单、outline-ch34:§本质 / 大纲原则
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F4
- §3.2 RESOLVED — F-b43e63309d09 — "长度按 P-9 裁到最后一个 PT_LOAD"
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch2. 四条不变量、fact:fact#F5
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch3. 决策清单
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.2 OK — 对照 outline-ch34:§4.2
- §4.3 OK — 对照 outline-ch34:§4.3、code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch4. 衔接声明
- §4.5 OK — 对照 outline-ch34:§4.5
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch4. 衔接声明
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1
- §4.8 OK — 对照 outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照 outline-ch34:§4.9

## Probes
- 缺数字: §3.1.1 的 riscv64 U-Boot shim 行只说「六个串口路标全部出现」，六个路标名不在正文，查路标仍要打开脚本。
- 回读: §4.5 的落地区容量与 §3.2.3.1 的 wire 分区容量是两套数，核对同一载荷要在两处对读。
- 回读: §4.6 的运行期字段偏移（48/56/64/72）与 §3.2.3.1 的信封表同源，改动一处必须核另一处。
- 缺失速查: §3.2.1 首次介绍四个类型时没有一行嵌套式 `KernelInfo { report, authority }`，要读到本节后段或 §4.4 才拼得出。
- 未读懂处: §4.4 的 `BootReport` 节选里「没有 startup-object 片段：这些值都是内核从编译期常量重新推导的」紧挨 `kern_*` 三字段，容易被读成 `kern_*` 由常量推导；文件路径实际由 PT_LOAD 算出。
- 结构判定: §4 的阅读顺序行与 §4.1–§4.9 的节序一致，随机打开一节可按该行回到相邻节。

SUBAGENT WORK END
