<!-- wf5 {"body_sha": "73b968a10235e618c98bb37fa6f3b1d8ae2549413276295e57c13aa7e4586900", "commit": "4f68274efc8f1a90ead04877d8f92054f8521153", "dispatch": "ses_wf502highebodych606referee9f3849a8b84", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r06-b6e4b6db/artifact/body-ch6-730ca097.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch6/r06-b6e4b6db/reference.prompt.md": 1.0}, "role": "reference", "round": "r06", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch6", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "outline-ch6": "3cae697da05f327e2c0ecdc35b38917dcd8cf19b3b1ef720b6fc1a074194df49"}} -->
## Findings
- [P3] §6.1 — 第 2 行确认动作只列 L3b/L5，漏了大纲承诺的 L9；第 6 行怀疑对象只写镜像跨距不是大页粒度整数倍，漏了虚拟/物理基址未按大页对齐这一同样触发 `NoKernelPageSize` 的条件，确认动作也漏了大纲列出的 L0/L3b/L3c — 第 2 行补 L9；第 6 行怀疑对象补「或虚拟/物理基址未按大页对齐」，确认动作补 L0/L3b/L3c — 依据: outline-ch6:§6.1
- [P3] §6.2 — 第一组注释只写 LOAD 平移量、行数与段名和首段 PhysAddr，未写大纲与 §6.1 第 3 行都要求的 LMA 重叠比对，从路由表跳到第一组的读者找不到这项检查 — 在「关键行」注释后补一行「比对多个 LOAD 行的 `p_paddr` 是否相同（LMA 重叠）」 — 依据: outline-ch6:§6.2, outline-ch6:§6.1, §6.1
- [P3] §6.2 — 第五组预期段两处「是boot-shim 镜像」中英文之间缺空格 — 改为「是 boot-shim 镜像」 — 依据: outline-ch6:§6.2
缺数字: §6.1 第 2 行确认动作只写 `readelf -lW` 看 `p_vaddr`/`memsz`，没有列出高半映射期望的边界值（`kern_virt_base` 与 `kern_virt_base + kern_size`），读者要回读 §3.3/§4.5 才能判断范围是否覆盖故障地址。

## Verdicts
- §6 OK — 依据: outline-ch6:§构件声明、outline-ch6:§Ch6 大纲（诊断）；章首段采用约定首句，与现象分诊主题一致。
- §6.0 OK — 依据: outline-ch6:§构件声明、outline-ch6:§6.1、outline-ch6:§6.2；导读给出进入点与阅读前提，可路由到分诊表与命令节。
- §6.1 OK — 依据: outline-ch6:§6.1、code:§Ch2. 四条不变量；表覆盖八类症状，仅余 P3 记录项，不影响路由。
- §6.2 OK — 依据: outline-ch6:§6.2、code:§Ch2. 四条不变量、code:§Ch3. 决策清单；五组命令、关键行与预期输出齐备，仅余 P3 记录项。
- §小结 OK — 依据: outline-ch6:§构件声明、outline-ch6:§Ch6 大纲（诊断）；提供现象→小节路由表。
- §术语 OK — 依据: outline-ch6:§构件声明；四条术语对应正文速查入口。

## Probes
- 缺数字: §6.1 第 2 行要核对的 Step 2 覆盖范围没有给出可对照的数值端点，读者需回读 §4.3 的 Step 2 才能配合 `readelf -lW` 读数判断。
- 回读: §6.1 第 4 行「SP 落在低半即命中」需要回读 §4.4 的换栈约定才能把高半/低半判据换算成具体地址。
- 未读懂处: §6.1 第 7 行「§5.3 的 `fp_zero` 断言覆盖它」需要回读 §5.3 才能确认该断言在哪条检查里。
- 结构判定: §6.1 表到 §6.2 五组命令的跳读路径成立，五组命令按静态布局→动态异常→GDB 读值排列，可逐组查用。

SUBAGENT WORK END
