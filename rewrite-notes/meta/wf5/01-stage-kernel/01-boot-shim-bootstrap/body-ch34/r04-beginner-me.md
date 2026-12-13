<!-- wf5 {"body_sha": "0475797ce90bf3365384efc05bfb9fd985c3cf8f54bd1fd6fb85082315c28d80", "commit": "b063e933f5ed5825f115c4178fea4618eef8cd59", "dispatch": "ses_wf501bootbodych304beginn1360790b1d17", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r04-575d26c7/artifact/body-ch34-1dd36563.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r04-575d26c7/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r04", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §3.3 — 大纲 §3.3 承诺读者能回答「伪造 2 为什么会整包拒绝」，正文只写了 `ram_authority` 的 0/1 取值，没有说未知值在解码时被拒（`BadRamAuthority`、整包 fail-closed）。最小修法：在 `RamAuthority` 段后补一句「wire 侧 `ram_authority` 只接受 0/1，其他值解码即拒绝（`BadRamAuthority`），整包 fail-closed，不落到 `KernelInfo`」。依据: outline-ch34:§3.3
- [P3] §3.6 — 本节末句「入口、自建表与 `medany` 细节分别见 §4.1、§4.3A 与 §4.6」把「自建表」指向 §4.3A，但 U-Boot 自建 MNXBOOT1 表的唯一展开处在 §3.5.1（§4.1 给准备顺序），§4.3A 只讲直核面的 DTB 几何、表选择与模块摆放，读者按指针找不到内容。最小修法：把「自建表」改指 §3.5.1，或改写为「入口见 §4.1、直核表选择见 §4.3A、`medany` 见 §4.6」。依据: outline-ch34:§3.6
- [P3] §4.1 — 「直核面的入口参数见 §3.6 与 §4.4」里 §3.6 已不再含入口参数（本节反而回指 §4.1），`a0`/`a1` 与 `DTB_PA` 实际只在 §4.4 有。最小修法：删掉「§3.6 与」，只留 §4.4。依据: outline-ch34:§4.1

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单、fact:pre
- §3.1 OK — 对照 outline-ch34:§3.1、code:§Ch1. 核心抽象、fact:fact#F4
- §3.2 RESOLVED — F-1442bd9f0092 — "MRB 指设备树 memory reservation block，内存预留块"
- §3.3 OPEN — 依据: outline-ch34:§3.3（未知 authority 值的拒绝没有落点）
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单、fact:fact#F5
- §3.5 RESOLVED — F-90528db670b9 — "`Cow` 的 `to_mut`/`make_mut`/`From` 会在调用点把 U-Boot 借用通路静默变成堆拷贝"
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch3. 决策清单、fact:fact#F3
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量、fact:fact#F2
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量、fact:fact#F2
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明、fact:fact#F3
- §4.1 OK — 对照 outline-ch34:§4.1、code:§Ch4. 衔接声明、fact:fact#F1
- §4.2 OK — 对照 outline-ch34:§4.2、code:§Ch1. 核心抽象、fact:fact#F5
- §4.3 RESOLVED — F-512051cbdcfa — "生产/测试段装载分界：`load_segments_into_buffer` 只在测试里编译，生产走 `load_segments_into_phys_memory`；越界段与低于 `buf_base` 的段各有夹具。"
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A、code:§Ch4. 衔接声明
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch1. 核心抽象、fact:fact#F1
- §4.5 OK — 对照 outline-ch34:§4.5、code:§Ch3. 决策清单、fact:fact#F1
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch3. 决策清单、fact:fact#F5
- §4.7 OK — 对照 outline-ch34:§4.7、code:§Ch4. 衔接声明、fact:fact#F1
- §4.8 OK — 对照 outline-ch34:§4.8、code:§Ch4. 衔接声明、fact:pre
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 未读懂处: §3.2.3.1 信封实占 128 B 而 ENVELOPE_CAP 为 256 B，中间 128 B 的用途没有说明；不影响继续阅读。
- 回读: §3.2.2 的「16 → 13 → 14 → 10」字段链需要对着现役 10 字段表逐项回算才能确认。
- 结构判定: 按 §4 开头的阅读顺序（入口链 → UEFI 九动作 → 取件 → 直核准备 → 发送视图与接收构造 → 落地区 → 换手 → C 对照 → Direct Map → 边界）能一路走通，没有断裂。

SUBAGENT WORK END
