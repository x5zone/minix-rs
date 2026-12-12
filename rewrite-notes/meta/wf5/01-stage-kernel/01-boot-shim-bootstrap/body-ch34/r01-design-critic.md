<!-- wf5 {"body_sha": "91baf8e916b70fd7941b94fa5a23cf31495524c12c0d190ae5432adf49956129", "commit": "94deda3bae4705a6a39b321db8e3b1b23987128e", "dispatch": "ses_wf501bootbodych301design456cd68a65ca", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r01-96ad0806/artifact/body-ch34-1e1b5529.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r01-96ad0806/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "601c4a3bc94323beae1d5763c532457b75efb85195bd311433c0c4ad535ee128", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "eb4b2605e1fb713319143ac5f8d97f3abdad2ed294665d0a3674f2036e4b8522"}} -->
## Findings
- [P1] §3.3 — §3.3 未兑现大纲承诺的三项内容：`reg` 字节长度非整倍时投影前拒绝、`AddressDomain::Virtual` 作为 wire tag 1 由来源门拒绝、`/memory` 页对齐与 C `add_memmap` 的 `[ARCH]` 差异（三架构实现各异、语义同一）；整篇正文都没有这三项。 — 在来源记录段后补一段：`UnsupportedMemoryReg` 拒绝、tag 1 保留与普通记录拒绝（P-6-B）、`[ARCH: C 对起点 roundup、长度独立 rounddown；Rust 取 rounddown(addr+len) 作末端，未声明页不交给分配器]` 并点明实现各异、语义同一。 — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- [P2] §3.2 — 「`KernelInfo.user_sp` 与 `KinfoStruct.user_sp` 同名不同物：前者是交接结构的字段」在当前代码里不成立：v10 已从 `KernelInfo` 删除 `user_sp`，现役结构只有 `report` 与 `authority`。 — 改成「v10 之前同名不同物：前者曾是交接结构的字段，v10 已删除；现在只剩 `KinfoStruct.user_sp`」。 — 依据: code:§Ch3. 决策清单
- [P2] §3.2 — §3.2.2 的 P-7 `[ARCH]` 标签与设计 P-7 不一致：缺「显式 4 B `_padding` 尾部对齐填充并保证零值」与「C 在 `ac_layout` 下由 `cstart` 改写 `user_sp` 的分支未移植」；代码 `kinfo_payload()` 显式写 `_padding: [0; 4]`，并有 ac_layout 的 `[ARCH]` 注记。 — 按设计 P-7 原文补齐标签的两项。 — 依据: code:§Ch3. 决策清单
- [P2] §3.4 — 正文把 bump 区间换手标成「设计 P-6」并写「bump 区间归 P-6」；P-6 是取件面/发送语义收敛，不承担分配器所有权，大纲只写「bump 换手是 01 的交接约定」、D-I3 的 `BootStorage` 只拥有交接数据表。 — 两处改为「01 的交接约定（不归设计侧 I3）」，并删掉小结里的「P-6 续游标」。 — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- [P2] §3.1 — 「C 侧仍是 Multiboot」以偏概全：earm 端口走 `bootargs`，不是 Multiboot；大纲 §3.1 要求写明这一点。 — 改成「i386 C 路径仍是 Multiboot；earm 端口走 bootargs」。 — 依据: outline-ch34:§3.1, fact:fact#F2
- [P3] §3.7 — 直核门链写成无条件「再跑 `authority_has_source_record` 可信链断言」；代码只在 `source_records` 非空时断言，空记录测试内核走宽松路径。 — 补「（来源记录非空时）」。 — 依据: code:§Ch2. 四条不变量

## Verdicts
- §3 OK — code:§Ch3. 决策清单
- §3.1 OPEN — 依据: outline-ch34:§3.1, fact:fact#F2
- §3.2 OPEN — 依据: code:§Ch3. 决策清单
- §3.3 OPEN — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OPEN — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）
- §4.1 OK — outline-ch34:§4.1
- §4.2 OK — outline-ch34:§4.2
- §4.3 OK — outline-ch34:§4.3
- §4.4 OK — outline-ch34:§4.4
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 必读覆盖: 9/9 从头读完（提示、design-critic brief、L0、doc-review、style、正文切片 837 行、大纲、设计、fact）。
- 设计对照: P-1/P-5/P-6/P-7/P-8 与正文逐条比对；数字类断言（信封偏移、分区容量、store 容量、字段数）与 handoff_v1.rs/kernel_info.rs/globals.rs 一致。
- C 源对照: pre_init.c、pg_utils.c、kernel.lds、memory.c、main.c 与 §3.2/§3.4/§4.7 的 C 描述一致；earm 的 bootargs 是唯一覆盖缺口。
- 三架构: §3.4.3 的 TTBR/CR3/satp 对照与三份 paging.rs 的 256–511 范围一致；§3.6 的「实现各异、语义同一」合格。
- 未读懂处: §3.2.2 字段计数链「16 → 13 → 14 → 10」的 16 起点没有出处，只能从后文倒推。
- 可删句: §3.2.2 的 user_sp 对比句在 v10 后只剩一半信息，可并进台账。
- 结构判定: Ch3 讲设计取舍、Ch4 讲实现落点，两章职责没有互相复述。

SUBAGENT WORK END
