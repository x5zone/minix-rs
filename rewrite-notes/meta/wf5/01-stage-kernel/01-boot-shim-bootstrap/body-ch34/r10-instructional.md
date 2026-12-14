<!-- wf5 {"body_sha": "06d02b3b2237f081db98dea669850c052bb93c3039fc5782c00fe2f518457b18", "commit": "86d670fa57fee81774e3cf79b60b8a6b70ef4f20", "dispatch": "ses_wf501bootbodych310instru5d4c53b15235", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r10-4e9b2afa/artifact/body-ch34-f92a44eb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r10-4e9b2afa/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r10", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §3.2 — 字段去向表自称「19 行」、正文另有四处写「22 个字段」，但表实为 20 行，按合并行计 23 个字段，数字互相矛盾，读者按表核对会对不上。 — 与 C `kinfo_t` 的字段重数后，把行数、字段数与三处「22 字段表」一次对齐（或合并多余一行）。 — 依据: outline-ch34:§3.2

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OPEN — 依据: outline-ch34:§3.2
- §3.3 OK — outline-ch34:§3.3, fact:fact#F5
- §3.4 OK — outline-ch34:§3.4, fact:fact#F5
- §3.5 OK — outline-ch34:§3.5
- §3.6 OK — outline-ch34:§3.6, fact:fact#F3
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1
- §4.2 OK — outline-ch34:§4.2
- §4.3 OK — outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 未落地前置: §3.2.3.1 的信封字段 bump_base/bump_next/bump_end 先于 §3.4.2 的 bump 分配器解释出现，首读缺一句「bump 是引导期页表页的线性分配游标」的前置说明。
- 结构判定: §4.6 一节并列换手游标、信封四字段、扣除读法、U-Boot 池共享、arena 生命周期、pt_alloc 注册与跳转探针等多组主题；建议拆小节或给每组加一句小标题，降低工作记忆负荷。

SUBAGENT WORK END
