<!-- wf5 {"body_sha": "d4c14c7eb7aca2437cc0cd4ed14abcd15173571acc01371a0671517e5f1dadb9", "commit": "dda0f431c6ed646576d04f947aeea2a97e06722d", "dispatch": "ses_wf502higheoutline08instru5fe9a693a5a3", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch6/r08-8da1a681/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r08", "rules": "bd09d2a4b7ff84ca", "unit": "outline-ch6", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §6.1 — 分诊表有几处判据落点与 §6.2/`check-layout.sh` 对不齐：②「范围不足」只指 L3b/L5 漏 L9（span == `KERN_SIZE`），⑤ 把 `NoKernelPageSize` 只归因于跨距非大页整数倍、只指 L5/L9 而漏了虚拟/物理基址页对齐（`layout_satisfies` 同样要求基址为页大小整数倍，对应 L0/L3b/L3c），③ 的「§6.2 第一组的 `p_paddr` 比对」在 §6.2 第一组没有对应检查项 — 在 ② 的确认命令补 L9；在 ⑤ 的怀疑对象补「或虚拟/物理基址未按大页对齐」并把确认命令扩为 L0/L3b/L3c/L5/L9；在 §6.2 第一组补「比对各 `LOAD` 行 LMA 是否重叠」 — 依据: §6.1, §6.2, code:§Ch2. 四条不变量, fact:fact#F1
- [P3] §6.2 — 第三组只写「看 `PASS`/`FAIL` 行与退出码 0/1/2」、学会什么又要求能解释退出码，但讲什么未给出 0/1/2 的含义（`check-layout.sh` 中 0=全部 PASS、1=有 FAIL、2=用法错误或缺少 readelf/nm） — 在第三组的预期读数中补一句三个退出码的含义 — 依据: §6.2, code:§Ch3. 决策清单

## Verdicts
- §02-higher-half-kernel — Ch6 大纲 OK — 对照 §本质 / 大纲原则, §构件声明, §Ch6 大纲（诊断）, code:§Ch3. 决策清单, fact:fact#F1
- §本质 / 大纲原则 OK — 对照 §构件声明, code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §构件声明 OK — 对照 §本质 / 大纲原则, code:§Ch3. 决策清单
- §Ch6 大纲（诊断） OK — 对照 §本质 / 大纲原则, §6.1, §6.2, code:§Ch2. 四条不变量, fact:fact#F3
- §6.1 OPEN — 依据: §6.1, §6.2, code:§Ch2. 四条不变量, fact:fact#F1
- §6.2 OK — 对照 §6.2, code:§Ch2. 四条不变量, code:§Ch3. 决策清单, fact:fact#F1

## Probes
- 前置缺口: §6.1 ① 依赖 §4.3/§4.4 的故障时刻与 riscv64 `delta` 反例、§5.3 的 `fp_zero` 与阶段路标，Ch6 只回指不重讲；读者缺这三处判据就无法把故障地址与日志位置对应到三类故障时刻。
- 结构判定: 检查过的最强结构风险是 §6.1 的确认动作整列前向引用 §6.2 尚未定义的第 N 组命令（依赖边 §6.1 → §6.2 反向出现）；但每行同时写明核对物件（异常日志、GDB 读数、readelf），§6.2 按同编号逐组展开，属索引式前向引用而非依赖倒置，节序仍成立。
- 教学深度: §6.1 的七行分诊表与 §6.2 的五组命令都给出可检查问法与具体预期读数，`AT()` 误判反例与 `FAIL:` 五条入口判据提供失败形态，教学深度达标。

SUBAGENT WORK END
