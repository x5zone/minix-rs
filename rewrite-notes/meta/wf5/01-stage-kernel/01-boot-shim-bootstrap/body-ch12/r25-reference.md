<!-- wf5 {"body_sha": "983fef84b904b6eae3c58c43e7c29063244827111f9e78507a68056efee2ae32", "commit": "fad0bbc024d6fd2c1cd930bf2492b21afe5d710d", "dispatch": "ses_wf501bootbodych125refere284fc683bdf2", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r25-a4cca106/artifact/body-ch12-b0373cec.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r25-a4cca106/reference.prompt.md": 1.0}, "role": "reference", "round": "r25", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.4 — 「三件套、四条不变量与三条路径行均齐」在速查时易被读成「构造路径总共三条」，而主线与 §1.3 都把路径身份和数量交给 Ch3 锚定 — 改为「两条真实路径行与一条示意行均齐」 — 依据: outline-ch12:§1.4
- [P3] §2.0 — `.usermapped` 在 Ch2 首次出现处只用「最终全局」带过，随机从 §2.0 读起时拿不到任何指路（指向 02 篇的说明只出现在 §1.0/§1.1） — 在首次出现处补半句，如「02 篇定义的共享映射节」 — 依据: outline-ch12:§2.0

## Verdicts
- §1 OK — 对照 outline-ch12:§1.0、outline-ch12:§1.1、outline-ch12:§1.2 与 fact:fact#F1
- §1.0 OK — 对照 outline-ch12:§1.0 与 fact:pre；三问与两条边界（03/02 篇）齐备，且不提前命名破坏形态
- §1.1 OK — 对照 outline-ch12:§1.1 与 fact:fact#F1；三对象的产生/消费/窗口逐项可查，节名统一指向 02 篇
- §1.2 OK — 对照 outline-ch12:§1.2 与 fact:fact#F2；四行判据＋破坏形态齐备，并给 I→§2.0/§2.1 的代码路由
- §1.3 OK — 对照 outline-ch12:§1.3 与 fact:fact#F3；两真实路径＋一条示意行，明确写出「实现各异、语义同一」，并声明总数归 Ch3
- §1.4 OK — 对照 outline-ch12:§1.4；自检表 3+4+3 行加缺项汇总行，逐行回指 §1.1–§1.3
- §2 OK — 对照 outline-ch12:§2.0、outline-ch12:§2.1 与 fact:fact#F1；承接段交代「为什么是复制而不是把暂存当全局」
- §2.0 OK — 对照 outline-ch12:§2.0 与 fact:fact#F1；两次复制的源/目标/长度成表，失败形态止于「缺哪条不变量」
- §2.1 OK — 对照 outline-ch12:§2.1 与 fact:fact#F2；按 I4→I2→I3 展开，NULL→strncmp 链与题注边界齐全，三步行序表收束
- §2.2 OK — 对照 outline-ch12:§2.2 与 fact:fact#F5；构造侧先扣减后页对齐的时序有节选与结论，字段表逐行回指 I1/I2/I4 并标明非全集
- §2.3 OK — 对照 outline-ch12:§2.3 与 fact:fact#F2；五步清单与 §2.1 同序，并与 §1.4 概念表分列两层

## Probes
- 缺数字: §2.2 字段表 — `NR_BOOT_PROCS`/`MULTIBOOT_MAX_MODS`/`MAXMEMMAP` 只给符号不给数值，查容量须跳 param.h
- 缺数字: §2.0 复制表 — `sizeof(kinfo)`/`sizeof(kmess)` 未给字节数，想估算缓冲大小的读者须跳 type.h 与 param.h
- 回读: §2.1 开头只用「板号/形状/顺序」描述 I4/I2/I3，要认编号须回 §1.2 表，一跳可达
- 回读: §2.3 末句「两张表都填得出来」要求同时对照 §1.4 与 §2.3 两张表，跨章跳一次，指路已给
- 结构判定: 章首段位置正确，`#### 小结` 层级与同篇 02/03/04 篇一致；§1.4 概念表与 §2.3 代码表分工清楚，无明显重复
- 可删句: §2.2「术语沿用 §1.2」后再列 I1/I2/I4 同义说明，两句可并作一句，不影响查检
- 检索入口: 全章没有「篇边界速查表」，下游归属散见 §1.0/§1.2/§2.2 末段，随机查篇归属需两处比对

SUBAGENT WORK END
