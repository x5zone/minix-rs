<!-- wf5 {"body_sha": "7ff4c4696d68251321063ffe0f81c9b98baeeb6f21e8314beb6eda7d2248a702", "commit": "b74bd41e5fc5bc91bcc75bdcdc92cb642fad028f", "dispatch": "ses_wf501bootbodych101beginndd20b3960f27", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r01-b95289aa/artifact/body-ch12-dd4298ff.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r01-b95289aa/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r01", "rules": "5c1fcd6749d0d48e", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.1 — 首段写“构建这份副本”但未点明是“什么的副本”，初读者容易把它误解成对某个原始结构的拷贝而非暂存对象。 — 最小修法：把“构建这份副本”改为“构建一份暂存 `kinfo`”，下文“这份副本”同步改为“这份暂存 `kinfo`”。 — 依据: outline-ch12:§1.1, fact#F1
- [P3] §1 — 章首段第三句提前出现 `image[]`/`boot_procs`/`kmain` 名称，读者此时还没建立三对象概念，会短暂停顿。 — 最小修法：先用“内核自带的进程镜像表会覆盖进程表字段”做概念表述，再在括号里给出符号名。 — 依据: outline-ch12:§Ch1 大纲（理论）, outline-ch12:§1.1

## Verdicts
- §1 OK — 对照 outline-ch12:§本质 / 大纲原则、outline-ch12:§Ch1 大纲（理论），章首散文点出“复制成内核可消费形状”主线，未出现过程痕迹或禁用词。
- §1.0 OK — 对照 outline-ch12:§1.0，三问（带什么/何时带/带成什么形状）与边界（`cstart` 内部归 03、链接/高半归 02）齐全，未提前展开破坏形态。
- §1.1 OK — 对照 outline-ch12:§1.1、fact#F1，三对象的产生者/消费者/可用窗口逐一可辨，`image[]` 与 `kmessages` 非 loader 载荷的说明到位。
- §1.2 OK — 对照 outline-ch12:§1.2、fact#F2，I1–I4 名称/判据/破坏形态完整，复制先于使用、形状一致、下游顺序、缺省有来源四条可逐条核对。
- §1.3 OK — 对照 outline-ch12:§1.3、fact#F3、fact#F4，两条真实 C 侧路径与 riscv64 示意路径并列，明确写出“实现各异、语义同一”，且标注 riscv64 在 Minix3 C 侧无实现。
- §1.4 OK — 对照 outline-ch12:§1.4、outline-ch12:§1.1、outline-ch12:§1.2、outline-ch12:§1.3，自检表覆盖接收对象/不变量/构造路径三层，回收点能回指前文，末行缺项为元信息。
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）、outline-ch12:§本质 / 大纲原则，章首一句承接 Ch1 并把问题落到 `kmain` 第一段复制动作，角色清楚。
- §2.0 OK — 对照 outline-ch12:§2.0、fact#F1，两次 `memcpy` 的源/目标/长度与顺序依赖解释清楚，失败形态落在“缺哪条不变量、坏在哪类数据”。
- §2.1 OK — 对照 outline-ch12:§2.1、fact#F2，按 I4→I2→I3 顺序给出代码落点，`env_get` 返回 NULL 与 `get_board_id_by_name` 无 NULL 守卫的链路可读，ARM 边界说明不过度展开。
- §2.2 OK — 对照 outline-ch12:§2.2、fact#F5、fact#F1，构造侧记账到 I1 复制的链路可追，字段表覆盖 I1/I2/I4 相关字段并标注非全集，未把 I3 误写成字段判据。
- §2.3 OK — 对照 outline-ch12:§2.3、outline-ch12:§2.0、outline-ch12:§2.1，代码层检查清单按 `kmain` 实际顺序排列，与 §1.4 概念自检表分工明确。

## Probes
- 未读懂处: §1.2 I4 把“未知非空名映射为 0 当板号”列为破坏形态，但未交代 0 在板号体系里为何视为失效值，初读需要自己补这层常识。

SUBAGENT WORK END
