<!-- wf5 {"body_sha": "1c502286e8a5be964792006cffdb57047b6ae72b761f6fecae75bd545592a2ae", "commit": "73ea1778377849db121dd8ca2adc605a1b2e4fe4", "dispatch": "ses_wf501bootbodych318refere15305538d4fb", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r18-cbeeb36c/artifact/body-ch34-29b86800.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r18-cbeeb36c/reference.prompt.md": 1.0}, "role": "reference", "round": "r18", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P3] §3.4 — `freepde_start 的旧 wire 名` 是伪标识符：wire 侧本名就是 `freepde_start`，四处引用（含 §3.4.3 标题）按标识符都查不到，且「旧」属过程叙事。 — 四处统一改回 `freepde_start`，必要时加一句「wire 侧同名」。 — 依据: outline-ch34:§3.4
- [P3] §4.1 — 「`a0`/`a1` 的来源在本节上文」是空指路：上文只讲 v1 的 `a0 = arena`，直核的 `a0`/`a1` 在这句才首次出现，而 §4.4 又回指 §4.1，两处成环。 — 删该括注，在首次出现处写清来源，§4.4 指向它。 — 依据: outline-ch34:§4.1
- [P3] §4.2 — 失败出口列混用 `halt` 与 `panic` 且未定义区别，动作 6 还列了「源缺失 → 空表」这类非致命结果。 — 全列统一为一种标签（panic → halt），非致命结果移出该列，或表前一句定义二分。 — 依据: outline-ch34:§4.2
- [P3] §4.6 — `resume_after_v1_decode` 全章只出现一次，无锚点无释义，读者查不到它是什么、在哪定义。 — 补锚点 [resume_after_v1_decode](os/kernel/src/lib.rs) 或一句释义，否则删名。 — 依据: outline-ch34:§4.6

## Verdicts
- §3 OK — 依据: outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — 依据: outline-ch34:§3.1, code:§Ch1. 核心抽象, fact:fact#F4
- §3.2 OK — 依据: outline-ch34:§3.2, code:§Ch1. 核心抽象, code:§Ch3. 决策清单
- §3.3 OK — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 RESOLVED — F-349947f847b6 — "引导期页表页分配器的换手"
- §3.4 RESOLVED — F-98c7bb243128 — "这里用一对起止符号而不是单一起点，是因为下游要的是半开区间 `[start, end)` 的长度"
- §3.5 OK — 依据: outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — 依据: outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — 依据: outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — 依据: outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — 依据: outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 RESOLVED — F-deeda1a3b7d9 — "顺序上有三条硬边界：序列化在 EBS 之前（动作 7 早于动作 8），分类与 EBS 是同一个步骤（动作 8），EBS 之后的复核与跳转是动作 9。"
- §4.3 OK — 依据: outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 依据: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — 依据: outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — 依据: outline-ch34:§4.5, code:§Ch2. 四条不变量
- §4.6 OK — 依据: outline-ch34:§4.6, code:§Ch4. 衔接声明
- §4.7 OK — 依据: outline-ch34:§4.7, code:§Ch4. 衔接声明, fact:fact#F3
- §4.8 OK — 依据: outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — 依据: outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 缺数字: §4.2.1 列出整图级容量上限 `SIDE_CAP`，但全章没给它的值（源码为 64）与落点，参考读者无法判断 side 能装多少条。
- 速查缺口: §4.5 落地区表与 §3.2.3.1 wire 分区表没有共同键，核对同一载荷容量要跨两节手工配对（如 `sources` ↔ `SOURCE_RECORD_STORE`）。
- 回读: §4.7 的 `alloc_pagetable` 行只写「6 页静态池 → 注册式分配器」，i386 6 页与 earm 24 页 × 1 KiB 的差异只在 §3.4.2，查这一行必须回跳 Ch3。

SUBAGENT WORK END
