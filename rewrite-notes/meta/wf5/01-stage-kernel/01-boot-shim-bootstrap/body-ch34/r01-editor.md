<!-- wf5 {"body_sha": "bcb7bb3f0e1ec5c8a2835d59070848740193888d72b73b7b4eb5039984877598", "commit": "94deda3bae4705a6a39b321db8e3b1b23987128e", "dispatch": "ses_wf501bootbodych301editordd26b2ef553e", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r01-96ad0806/artifact/body-ch34-1e1b5529.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r01-96ad0806/editor.prompt.md": 1.0}, "role": "editor", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "601c4a3bc94323beae1d5763c532457b75efb85195bd311433c0c4ad535ee128", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "eb4b2605e1fb713319143ac5f8d97f3abdad2ed294665d0a3674f2036e4b8522"}} -->
## Findings
- [P0] §3.2 — 十条参数分歧表的 C 行为列与 `pre_init.c:mb_set_param` 不符：C 删除的是首条同名记录（不论它在缓冲区的位置）后在末尾追加新值，不是“否则旧条留原位”；`main.c:get_value` 区分大小写，外部大写 `ARCH`/`BOARD` 不会遮蔽小写生成键。 — 按 C 源重写第 1–3 行的 C 行为/可观察列，尤其“删除任意位置的首个同名记录；单副本时新值胜出”。 — 依据: outline-ch34:§3.2, fact:fact#F2
- [P1] §3.3 — 大纲 §3.3 的承诺未兑现：正文没有 `/memory` 页对齐的三架构 `[ARCH: ...]` 对照、没有 `reg` 字节长度非整元组宽度时的投影前拒绝、也没有 `AddressDomain::Virtual` 作为 wire tag 1 被来源门拒绝的判据，导致“学会什么”里的 `reg` 长度拒绝与地址域 tag 1 两项无法落地，`[ARCH]` 页对齐对照也缺位。 — 在“五条路径”后补一段或三行判据（`DtbMemoryMap` 的 `reg` 长度校验、`Virtual` tag 1 拒绝、`[ARCH: C roundup 起点/rounddown 长度 vs Rust rounddown 末端；来源审计与权威过滤语义同一]`）。 — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- [P2] §3.2 — “现役 `KernelInfo` 只有 10 个字段”与结构定义不符：`KernelInfo` 只有 `report` 与 `authority` 两个字段，九个载荷字段在 `BootReport` 里；§4.4 自己也写“把这九个字段存成一份 `BootReport`”。 — 改成“`KernelInfo` 的语义载荷共 10 个字段（`report` 内 9 个 + `authority`）”，或按嵌套结构写两个字段。 — 依据: code:§Ch1. 核心抽象, outline-ch34:§3.2
- [P2] §3.2 — §3.2.2 一节点了字段计数/退场账、两种控制台、十条参数分歧与 `GET_KINFO` 外部面四个主题，和 outline 把参数分歧单列为 §3.2.2 的结构不符，读者找不到参数规约的主线。 — 把十条分歧表拆成独立小节（按 outline 的 §3.2.2），把字段计数/退场账并回 §3.2.1；内容不删。 — 依据: outline-ch34:§3.2
- [P2] §3.3 — 非 strict 的 `KernelInfo::validate` 不是现行符号：非 strict 入口是 `BootReport::validate_before_tables`（内部 `validate_view(None)`），`KernelInfo` 只有 `validate_requiring_sources`。 — 把符号改为 `BootReport::validate_before_tables`，或写“非 strict 的 `validate_view(None)` 分支”。 — 依据: code:§Ch2. 四条不变量, outline-ch34:§3.3
- [P3] §3.2 — `KernelInfo.user_sp` 用现在时描述已删除字段，读者会以为它还在；紧接的“v10 删除的是前者”才纠正。 — 改为“v10 之前的 `KernelInfo.user_sp`”或“已删除的 `KernelInfo.user_sp`”。 — 依据: outline-ch34:§3.2, code:§Ch3. 决策清单
- [P3] §3.5 — “复核否定项可以直接运行”后的 `grep` 命令是 Ch6 诊断形态；Ch3/Ch4 的读者不需要在正文执行命令，命令也不承担本节论证。 — 删命令句，改成一句“`os/kernel/Cargo.toml` 的依赖表里没有 boot-shim/uefi”；若要保留验证，移到 Ch6。 — 依据: outline-ch34:§3.5, code:§Ch4. 衔接声明

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单；子节问题定位在 §3.2/§3.3
- §3.1 OK — outline-ch34:§3.1, code:§Ch4. 衔接声明
- §3.2 OPEN — 依据: outline-ch34:§3.2, fact:fact#F2, code:§Ch1. 核心抽象
- §3.3 OPEN — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch4. 衔接声明；[P3] 只记录
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch3. 决策清单
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 OK — outline-ch34:§4.3, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch2. 四条不变量
- §4.5 OK — outline-ch34:§4.5, code:§Ch4. 衔接声明
- §4.6 OK — outline-ch34:§4.6, code:§Ch3. 决策清单
- §4.7 OK — outline-ch34:§4.7, code:§Ch4. 衔接声明
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 结构判定: Ch3 按“四个类型/所有权/门链”组织，Ch4 按“发送—落地区—接收”组织；章型清楚，但 §3.2 中段连续三张表后再次进入长表，密度需要随 [P2] 拆分缓解。
- 可删句: §3.1.1 末句「本表按路径列，不是路径计数：第一行覆盖两条 UEFI 路径，`riscv64 UEFI shim` 行是未接线路径。」——表格本身已按路径列，补句只解释排版。
- 回读: §3.7 的门链表能复述“每道门拒的失败类不同”，与 §4.4.1 的分工一致。
- 读者操作: §3.5 的 `grep` 命令是本章唯一的读者操作指令，已记为 [P3]。
- 中文惯用: 未发现 SL-12 禁用词；“取件/落地区/换手”都在首次出现处给了定义或上下文。
- 三架构: §3.6 的五行路径表点明了“实现各异、语义同一”；§3.3 缺了同一句式，见 [P1]。
- 角色: 编辑（结构/可读性/章型/术语）。
- 事实: 参数十条对照的 C 侧语义与 `pre_init.c:mb_set_param` 有出入，已记为 [P0]；其余代码锚点抽查与源码一致。

SUBAGENT WORK END
