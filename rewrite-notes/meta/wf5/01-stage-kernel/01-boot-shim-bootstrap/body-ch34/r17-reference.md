<!-- wf5 {"body_sha": "b2b9fadb6a789fc6d2ea0db16624a76283f8897dd8a125041177d813e0340e97", "commit": "c85f91b9f58992470be263dba32ec52ff67d5550", "dispatch": "ses_wf501bootbodych317refereb8d4495e3e36", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r17-24754e5e/artifact/body-ch34-f459df14.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r17-24754e5e/reference.prompt.md": 1.0}, "role": "reference", "round": "r17", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P1] §4.2 — 九动作表断在动作 2（单元格中间截断、反引号未闭合、右括号无配对），动作 3–9 没有行，表后直接转入分类判据；§4.1 的「UEFI 发送动作 1–9」、§4.9 的「§4.2 动作 4」与 §4.1 的 pair_and_classify 释义因此全部落空，也与 §4 章首「表中列数对齐」相反。 — 补全动作 2 行并补回动作 3–9 的四列行（动作/产出/归属/失败出口）。 — 依据: outline-ch34:§4.2, code:§Ch4. 衔接声明
- [P2] §3.4 — 小节链缺 §3.4.2：§3.4 引言承诺三个问题，实际只有 §3.4.1 与 §3.4.3，换手内容并进了 §3.4.1；两处「见 §3.4.2」（§3.2.3.1 的 bump 释义、§4.6 的 Step 0 fail-closed）没有落点。 — 补回 §3.4.2 标题并把换手段归位，或把 §3.4.3 重编号为 §3.4.2 并同步两处引用。 — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- [P2] §3.4 — §3.4.1 的「半开区间」句被两个链接（register、alloc_pt_page）加一个未配对右括号截断，反引号未闭合，读者无法知道指的是哪个半开区间。 — 补回形如 `[start, end)` 的区间记法，并把 pt_alloc 的那句独立成句。 — 依据: outline-ch34:§3.4, fact:fact#F5
- [P3] §4.1 — 直核入口参数的指路成环：§4.1 说 a0/a1 的来源见 §4.4，§4.4 却只提 a1 并回指 §4.1，a0 在 §4.4 没有落点。 — 把 a0/a1 说明移到 §4.4，或删掉 §4.1 的「见 §4.4」并保留已在 §4.1 的答案。 — 依据: outline-ch34:§4.1, outline-ch34:§4.4
- [P3] §3.5 — §3.5.1 写「UEFI 生产入口 prepare_and_enter_kernel_image 仍是独立入口（§3.6）」，但 §3.6 没有讨论这个入口。 — 改指 §4.1 的入口表或 §4.2。 — 依据: outline-ch34:§3.5, outline-ch34:§3.6
- [P3] §3.2 — §4.1 把参数分歧称为「十二条」，§3.2.2 只给 1–10 编号，第 11/12 条（前导空白、cttyline/cttybaud）只有散句，按编号查不到。 — 给两处单列补 11、12 编号，或把「十二条」改成「十条加两处」。 — 依据: outline-ch34:§3.2, code:§Ch3. 决策清单

## Verdicts
- §3 OK — 依据: outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — 依据: outline-ch34:§3.1, code:§Ch3. 决策清单
- §3.2 OK — 依据: outline-ch34:§3.2, code:§Ch1. 核心抽象
- §3.3 OK — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OPEN — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — 依据: outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — 依据: outline-ch34:§3.6, code:§Ch4. 衔接声明
- §3.7 OK — 依据: outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — 依据: outline-ch34:§3.8, code:§Ch3. 决策清单
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — 依据: outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OPEN — 依据: outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 OK — 依据: outline-ch34:§4.3, code:§Ch4. 衔接声明
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 依据: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — 依据: outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — 依据: outline-ch34:§4.5, code:§Ch3. 决策清单
- §4.6 OK — 依据: outline-ch34:§4.6, code:§Ch3. 决策清单
- §4.7 OK — 依据: outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — 依据: outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — 依据: outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 缺数字: §3.4.3 的「wire 版本 7→8 的字节数变化」没有字节数，所指的 §3.4.1 也没有
- 回读: §4.6 的四个运行期偏移需回读 §3.2.3.1 才有完整信封布局
- 回读: §4.2 的 LMA 全章未定义，需回读 Ch2 的 ELF 布局
- 结构判定: §4.2 的九动作表在动作 2 处断裂，动作 3–9 不能按表速查（已记 P1）

SUBAGENT WORK END
