<!-- wf5 {"body_sha": "059d38429378764b44458fb7c6668d518e6369cd514b8ab609b0ea24ed21d6e7", "commit": "94deda3bae4705a6a39b321db8e3b1b23987128e", "dispatch": "ses_wf501bootbodych301refere41dbef6a4ae2", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r01-96ad0806/artifact/body-ch34-1e1b5529.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r01-96ad0806/reference.prompt.md": 1.0}, "role": "reference", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "601c4a3bc94323beae1d5763c532457b75efb85195bd311433c0c4ad535ee128", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "eb4b2605e1fb713319143ac5f8d97f3abdad2ed294665d0a3674f2036e4b8522"}} -->
## Findings
- [P2] §3.4 — 本章两处用「设计 P-6」指分配器换手，但设计文档里的 P-6 是「三条生产链 + 两条直核辅助面按发送语义收敛」，且本章没有定义任何 P 编号，读者按 ID 查不到本章说的内容。 — 删掉编号，直接写「分配器换手（续游标不重发页）」。 — 依据: code:§Ch3. 决策清单, outline-ch34:§3.4
- [P2] §3.6 — §3.6 说「五条路径都接线」，而 §3.1.1 的现状表还列着未接线的 riscv64 UEFI shim，读者无法判断它是否属于这五条。 — 在 §3.6 或 §3.1.1 加一句「riscv64 UEFI shim 是五条之外的未接线路径」。 — 依据: outline-ch34:§3.6
- [P3] §3.2 — §3.2.2 在 §3.2.3 给出定义之前就使用「wire v10」，读者不知道 v10 指协议身份还是信封版本。 — 首次出现处加「（wire 信封版本，见 §3.2.3）」。 — 依据: outline-ch34:§3.2
- [P3] §3.2 — §3.2.2 先说 v10 删掉了 `KernelInfo.user_sp`，随后又写「前者是交接结构的字段」，读者无法判断该字段是否仍现役。 — 改成「被删的 `KernelInfo.user_sp`」。 — 依据: code:§Ch1. 核心抽象
- [P3] §3.1 — §3.1.1 以「六个串口路标全部出现」作为接线证据，却不列出这六个路标，读者只能跳到门外脚本里找。 — 在表内列出六个路标或注明脚本路径。 — 依据: outline-ch34:§3.6
- [P3] §3.1 — §3.1.1 与 §3.5.2 用「02 篇的 4.5 节」指路，却没有给出文档名，读者不知道 02 指哪一篇。 — 写成正式文档名或路径。 — 依据: code:§Ch4. 衔接声明
- [P3] §4.1 — 入口寄存器表只列三条 v1 路径，直核面的入口参数（riscv64 的 `a0`/`a1`、aarch64 的 `DTB_PA`）散落在 §3.6 与 §4.4。 — 表内补两行直核面，或加一句指路。 — 依据: outline-ch34:§4.1
- [P3] §4.5 — §4.5 自称「全文交接容量的权威」，但 wire 分区容量只在 §3.2.3.1，读者无法判断该查哪张表。 — 改称「进程内落地区容量的权威」并指向 §3.2.3.1。 — 依据: outline-ch34:§4.5
- [P3] §4.6 — arena 生命周期合同用「LastRead(arena) ≺ Publish(VMFreePages)」表达先后，却没有定义 ≺。 — 首用处加「（≺ 读作『先于』）」。 — 依据: outline-ch34:§4.6

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch1. 核心抽象
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OK — outline-ch34:§3.2, code:§Ch1. 核心抽象
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OPEN — 依据: outline-ch34:§3.4
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OPEN — F-02 依据: outline-ch34:§3.6
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1
- §4.2 OK — outline-ch34:§4.2
- §4.3 OK — outline-ch34:§4.3
- §4.4 OK — outline-ch34:§4.4
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9

## Probes
- 缺数字: §4.5 落地区表只给条目数（SOURCE_RECORD_STORE 296 条），不给字节容量；估静态占用要回 §3.2.3.1 查元素宽度。
- 回读: §4.6 的 resume_boot_pt_alloc 释义在 §3.4.2，直接打开 §4.6 的读者需要回读一次。
- 结构判定: 全章靠大量表格承载细节，主要查找入口是 §3.2 的五条主线与 §4.1 的入口表；没有术语索引，EBS、DM、v1/v10 这些缩写只能靠首次定义处。

SUBAGENT WORK END
