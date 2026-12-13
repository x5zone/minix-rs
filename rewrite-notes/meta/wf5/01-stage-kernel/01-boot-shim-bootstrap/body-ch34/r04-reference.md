<!-- wf5 {"body_sha": "607237caf28556f3c6ca7d76f2892c9342bd1068d95834e4b5d326e86a4959e0", "commit": "b063e933f5ed5825f115c4178fea4618eef8cd59", "dispatch": "ses_wf501bootbodych304refere70fbf5567e8a", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r04-575d26c7/artifact/body-ch34-1dd36563.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r04-575d26c7/reference.prompt.md": 1.0}, "role": "reference", "round": "r04", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings

- [P3] §4.1 — 直核入口参数只写「riscv64 用 `a0`/`a1`」，`a0` 的含义全文没有落点（§4.4 只解释 `a1` 是 DTB），同句指向的 §3.6 在收短后也不再含入口参数。 — 按 `bootface(boot_hart, dtb_pa)` 签名补写 `a0`/`a1` 各承载什么，并把 §3.6 指针改为 §4.4。 — 依据: outline-ch34:§4.1
- [P3] §4.1 — 「落盘入口」与全文的「落地区 / 落进 store / 落 `.bss`」不统一，且「落盘」在中文里默认指写磁盘，按「落地区」速查搜不到这一列。 — 列名与正文改为「落地区入口」或「store 入口」。 — 依据: outline-ch34:§4.1
- [P3] §3.6 — 本节收短后仍被当作细节出处：末段把「自建表」指到 §4.3A（那里是直核面的表选择，U-Boot 自建表在 §3.5.1），§3.2/§3.4.1/§3.5.2 又分别把通道形态定义、高半执行、收敛层指到这里。 — 末段按「U-Boot 表构建见 §3.5.1、入口见 §4.1、直核准备见 §4.3A、medany 见 §4.6」重写，其余三处重指 §4.1/§4.4。 — 依据: outline-ch34:§3.6

## Verdicts

- §3 OK — 对照 outline-ch34:§本质 / 大纲原则、outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单；设计侧不变量与接收侧同号不变量分开编号，章首段交代了本章要回答的四个问题。
- §3.1 OK — 对照 outline-ch34:§3.1、code:§Ch1. 核心抽象、fact:fact#F4；换代表按步骤分列，接线状态有唯一权威表，例外条款紧随其后。
- §3.2 RESOLVED — F-ceeda1bf162c — "`KinfoStruct` 是 32 B 的 GET_KINFO 载荷，88 B 共享页 ABI 是 `MinixKerninfo`"
- §3.2 RESOLVED — F-f07a2b4c3bfd — "字段计数链条的起点 16 是早期 Rust 快照字段数"
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch2. 四条不变量、fact:fact#F5；两表消费语义、`SourceRecord` 11 字段与 authority 过滤都有落点，三架构差异点明了「实现各异、语义同一」。
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单；bootstrap 字段删除、换手时间线表与 `free_upper_idx` 三条都能在节内查到。
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单；`FileLoader` 差异表在本节唯一展开，依赖方向有四份 Cargo 依据。
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch3. 决策清单；五条路径表与直核落位表齐全，三架构对照写明语义同一（指针问题见 Findings）。
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量；按路径分列门序，门与失败类的表可逐项查。
- §3.8 OK — 对照 outline-ch34:§3.8；四类失败对照各带不变量、正确做法与代码落点，小结回收四个决策。
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明；章首段给出阅读顺序，五条路径总表在 §3.6，本章按 §4.1–§4.9 展开。
- §4.1 OK — 对照 outline-ch34:§4.1、code:§Ch4. 衔接声明；入口表、寄存器表、Step 0–4 与稳定编号清单都落在节内。
- §4.2 OK — 对照 outline-ch34:§4.2；九动作表带产出/归属/失手，五步判定与两道内联闸可逐行对照。
- §4.3 RESOLVED — F-4e0956b0d4e3 — "两种 `FileLoader` 实现与 `FileBytes` 的差异、U-Boot 表构建的细节在 §3.5.1 已给出"
- §4.3 RESOLVED — F-b52825165674 — "生产/测试段装载分界：`load_segments_into_buffer` 只在测试里编译，生产走 `load_segments_into_phys_memory`"
- §4.3A OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖；准备段顺序与覆盖表和大纲逐行对应。
- §4.4 OK — 对照 outline-ch34:§4.4；两条构造路径、字段来源表、`kern_stack_top` 三条语义与四层校验都可查。
- §4.5 OK — 对照 outline-ch34:§4.5；六个落地区加名字池、切片视图与两个 VM 字段，容量权威在表内。
- §4.6 OK — 对照 outline-ch34:§4.6；四个名字先释义，信封偏移表与 arena 生命周期合同互补。
- §4.7 OK — 对照 outline-ch34:§4.7；C 函数逐行对位，判定列图例先给。
- §4.8 OK — 对照 outline-ch34:§4.8；只给概念入口与保证边界，归 02 的部分说得明确。
- §4.9 OK — 对照 outline-ch34:§4.9；按归属分四组，小结回收本章三组结论。

## Probes

- 缺数字: §4.5 的 `BOOT_MODULE_NAME_STORE` 只给「16（每槽）」，没有给槽数或总字节数，查名字池总容量要读者自己乘。
- 结构判定: Ch3 靠 §3.2 的五行主线与各节首句组织，Ch4 在 §4.1 给出阅读顺序与三套稳定编号；随机抽 §3.4、§4.2.1、§4.6 都能在节内或一次跳转内查到答案。

SUBAGENT WORK END
