<!-- wf5 {"body_sha": "0791f7f5ba44e5a6a70d8075a6410011723a37038b6e322ff91b6dc6f880b880", "commit": "0fcfccc608b3721be637c9a999ca35c00ba56ca4", "dispatch": "ses_wf501bootbodych113instru40dc4ed5ea03", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r13-a5f8f3be/artifact/body-ch12-c7b2b102.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r13-a5f8f3be/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r13", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.2 — I3 行给出 `BKL_LOCK`/`proc_init` 两个下游符号，又写“两者仅作下游边界标记（符号见 §2.1/§2.3）”，与大纲把 I3 符号落点留给 §2.1 的安排不一致，Ch1 读者多背两个非主线符号。 — 最小修法：该单元格只留 `cstart` 锚点，改为“在复制之后、下游进程初始化之前运行（符号落点见 §2.1）”。 — 依据: outline-ch12:§1.2
- [P3] §1.3 — earm 行“set_machine_id 解析板名，再调 get_parameters”的“再调”主语落在 set_machine_id 上，容易读成 set_machine_id 调 get_parameters，与 pre_init 先调 set_machine_id、再调 get_parameters 的调用链不符。 — 最小修法：改为“set_machine_id 解析板名；随后 pre_init 调 get_parameters（首句 setup_mbi）……”。 — 依据: outline-ch12:§1.3
- [P3] §1.3 — “发送侧”在 §1.3 括注里定义一次、§2.2 又定义一次，且 §1.3 写“术语定义见 §2.2”，同一术语三处指路互相绕。 — 最小修法：§1.3 只留“Rust 重写的发送侧；命名与分类见 Ch3 §3.6”，删“术语定义见 §2.2”，完整定义留在 §2.2。 — 依据: outline-ch12:§1.3, outline-ch12:§2.2

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, outline-ch12:§本质 / 大纲原则
- §1.0 OK — outline-ch12:§1.0
- §1.1 RESOLVED — F-d710210cbc20 — "第一个对象是暂存 `kinfo`（类型 `kinfo_t`）"
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F2
- §1.4 RESOLVED — F-607ecc55cd33 — "暂存 `kinfo`（`kinfo_t`）"
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F1

## Probes
- 未落地前置: §1.2 I4 — Ch1 只点名“键缺失→NULL→无守卫的 strncmp”这一破坏形态，NULL 穿透的调用链到 §2.1 才展开，理论章读者在这里只能先记住结论。
- 依赖图: §1.0 三问 → §1.1 三对象 → §1.2 I1–I4 → §1.3 三条构造路径 → §1.4 自检；Ch2 §2.0 两次复制 → §2.1 I4/I2/I3 → §2.2 字段表 → §2.3 清单，未发现逆序依赖。
- 结构判定: 对照大纲构件声明，Ch1/Ch2 小结在位；失败对照未以任何名字保留（只有大纲要求的“破坏形态/失败形态”句）；无最小示例、无章末术语表；§1.3 有“实现各异/语义同一”点题。
- 节序: 现行 §1.0→§1.4、§2.0→§2.3 与大纲一致，不需要调整节序。
- 工作记忆: §1.2 的 I3 行是全章负荷最高的非主线项（BKL_LOCK/proc_init 两个下游符号），已记 [P3]。
- 悬空概念: “发送侧”在 §1.3 定义一次、§2.2 再定义一次，且 §1.3 指向 §2.2 说“术语定义”，读者需要跨两处拼接，已记 [P3]。
- 路径总数: §1.3 只给 C 侧两条实路 + riscv64 一条示意，§1.4 明说完整身份与数量归 Ch3，未把三条写成全集。
- 回读: §1.4 自检表按组分行；I1 行答“复制先于使用”，kmess 的第二次复制在 kmessages 行，回读时两行合看才覆盖完整 I1。
- 机械门: doc-style-lint error=0；doc-citation-check 6/6 通过；anchor-zero 1 WARN（§1.4 表内 4 个符号无锚点，回指列承担导航）。

SUBAGENT WORK END
