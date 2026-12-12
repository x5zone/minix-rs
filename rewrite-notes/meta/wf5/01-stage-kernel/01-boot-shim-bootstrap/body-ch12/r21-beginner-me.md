<!-- wf5 {"body_sha": "b98fc6b41ee31b21d32e65580d1cc5845802860ca72d76d4dbd4afe1c6bc843b", "commit": "02b88482dca1390c2f94ed45eaab8a9ee37a11bc", "dispatch": "ses_wf501bootbodych121beginn61f09727142d", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r21-4e65d876/artifact/body-ch12-b5516724.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r21-4e65d876/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r21", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.1 — `kmessages`/`kmess` 的宏别名、字段声明名与两个同名缓冲区混在一起，`cbi->kmess` 和全局 `kmess` 同名不同物，初学者分不清字段与缓冲 — 在 §1.1 第二段首次出现处补一句：`kinfo_t` 的字段声明名是 `kmessages`，`glo.h` 的 `#define kmess kmessages` 让源码写作 `cbi->kmess`；最终全局的声明名也是 `kmessages`，两个对象分处 `pre_init.c` 与 `usermapped_data.c` — 依据: fact:fact#F1, outline-ch12:§1.1
- [P3] §1.4 — I1 的答案要点只写第一次 `local_cbi` 复制，漏掉第二次 `kmessages` 复制，与 §1.2 的 I1 定义和 §2.3 的两行 I1 不一致 — 改成“在 BSS 自检后先复制 `local_cbi`，再复制 `kinfo.kmess` 指向的 `kmessages`，然后才使用” — 依据: outline-ch12:§1.4, fact:fact#F2
- [P3] §2.1 — ARM 边界注记里的 `svc #00` 和 `POORMANS_FAILURE_NOTIFICATION` 没有一句中文说明这是 ARM 软中断、借引导器调试输出报错 — 在该句后补“（ARM 软中断，借引导器的调试输出报告失败）” — 依据: fact:fact#F2
- [P3] §2.2 — “bootstrap 指 02 篇定义的低侧 unpaged 引导段”里的 `unpaged` 与“低侧”没有中文解释，初学者不知道它指尚未建立分页映射的引导段 — 改成“低地址、尚未建立分页映射的引导段（02 篇定义）” — 依据: fact:fact#F5

## Verdicts
- §1 OK — outline-ch12:§本质 / 大纲原则, fact:pre
- §1.0 OK — outline-ch12:§1.0, fact:fact#F1
- §1.1 OPEN — 依据: fact:fact#F1, outline-ch12:§1.1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F1
- §1.4 OK — outline-ch12:§1.4, fact:fact#F1
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F2

## Probes
- 未读懂处: §1.1 第二段 —— `kmessages`/`kmess` 的别名、字段声明名与两个同名缓冲区混在一起，第一遍分不清 `cbi->kmess` 是字段还是全局。
- 回读: §2.2 字段表 —— 读到 `kmessages` 字段与 `kmessages` 消息缓冲区两行时，需要回翻 §1.1 和 §2.0 才能对上第二次 `memcpy` 的源与目标。
- 可删句: §1.2 首段的「发送侧」定义 —— 该词到 §1.3 末才用到，可移到 §1.3 或删去；不影响本轮的契约判断。
- 结构判定: Ch1 的“三问→I1–I4→§1.4 自检表”与 Ch2 的“两次复制→I4/I2/I3→§2.3 清单”两处闭环成立，未发现结构断裂。
- 三架构: §1.3 的两条真实路径与一条示意路径都点明“实现各异、语义同一”，未发现只并列机制的问题。

SUBAGENT WORK END
