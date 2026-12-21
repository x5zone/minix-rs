<!-- wf5 {"body_sha": "579147ac73d5b82af2eb11e33553a873ef83ca37a7939760ed86bd15c56ddd62", "commit": "bf01b7c2af2e23f656d3890997a51ee5dce1ffc5", "dispatch": "ses_wf502highebodych305refere30f99f7437c0", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r05-50e4a2aa/artifact/body-ch34-31ad9560.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r05-50e4a2aa/reference.prompt.md": 1.0}, "role": "reference", "round": "r05", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P2] §4.3 — 「两处实现约束」段末承诺「下面只说明当前守卫怎样避开它们」，但下文紧接着是无关的「入口栈对齐与 SSE」，读者按承诺找不到两处约束的避法；§3.6 又把这处失败形态指回 §4.3，两节互指成环。 — 把「下面」改为「上面」（Step 1 的窗口来源清单与 Step 2 守卫段就在上文），或在该段后补写两处约束各自的避法与失败形态。 — 依据: §3.6, outline-ch34:§4.3/4.4 建根与成对跳转
- [P3] §4.4 — 两处指路没有对号项：「（§4.4 其二）」在本节没有编号体系（全篇唯一的「其二」在 §4.3 的缓存属性段），「下面只列实现现状」位于本节末、下面已无内容。 — 前者改为「本节末三条实现约束的第二条」，后者删去或改为「这里只列实现现状」。 — 依据: §4.4, outline-ch34:§4.3/4.4 建根与成对跳转
- [P3] §4.5 — 两处内部指路落空：「§4.2 的第一处反向推演」在 §4.2 没有编号也没有「反向推演」标签；「这条分界与代价见 §3.8」在 §3.8 没有不重拷段的讨论（该分界只在 §3.1 一句与本节「不重拷自己的段」段）。 — 前一处改为「§4.2 的 BSS 清零分工段」，后一处改为「§3.1 的三形态登记」或删去指针。 — 依据: §3.1, §3.8

## Verdicts
- §3 OK — 对照: §3. Rust 设计决策, outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.0 OK — 对照: §3. Rust 设计决策, outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.1 OK — 对照: outline-ch34:§3.1, code:§Ch3. 决策清单
- §3.2 OK — 对照: outline-ch34:§3.2, code:§Ch3. 决策清单
- §3.3 OK — 对照: outline-ch34:§3.3, code:§Ch3. 决策清单
- §3.4 OK — 对照: outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — 对照: outline-ch34:§3.5, code:§Ch2. 四条不变量
- §3.6 OK — 对照: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单
- §3.7 OK — 对照: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch4. 衔接声明
- §3.8 OK — 对照: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch4. 衔接声明
- §失败现场： OK — 对照: outline-ch34:§Ch3 大纲（Rust 设计决策）, fact:fact#F1
- §4 OK — 对照: §4. 实现详解, outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — 对照: §4. 实现详解, outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — 对照: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, code:§Ch2. 四条不变量
- §4.2 OK — 对照: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OPEN — 依据: §3.6, outline-ch34:§4.3/4.4 建根与成对跳转
- §4.4 OK — 对照: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch4. 衔接声明
- §4.5 OK — 对照: outline-ch34:§4.5/4.6 完整路径与 C 对照, code:§Ch2. 四条不变量
- §4.6 OK — 对照: outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F1

## Probes
- 缺数字: §3.6 的 J3 步骤表只写每步建什么，没有规模量级（恒等窗口数、内核高半段数）；读者要跳到 §4.3 的 1024/256 页预算与 §3.5 的 2 MiB 粒度才拼得出。
- 回读: §4.3 的 Step 2 守卫段要回读 §3.6 的步骤表与同节 AlreadyMapped 语义；§4.4 的 delta 对照表要回读 §3.7 的栈对齐账，才能对上 sub rsp, 8。

SUBAGENT WORK END
