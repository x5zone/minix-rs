<!-- wf5 {"body_sha": "80a8ea5c4fa7f1187c18ffcdfcb46575981500a3e8c7c64110b21a665cce4a39", "commit": "fe70978cd5cc57aab610f95d2a250be9e9fc79be", "dispatch": "ses_wf501bootbodych320instrud32de422f062", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r20-533cb9e2/artifact/body-ch34-ba38fa23.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r20-533cb9e2/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r20", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P2] §3.4 — 正文说分配器换手「不是设计侧 I3 的主体」「不归设计侧 I3」，大纲 §3.4 的学会目标却要求「按 D-I3 说明换手为何是所有权问题」，两句相反。最小修法：保留正文（与 §3.2 的 D-I3 定义、设计 Ch2 一致），定向修改大纲该行口径并留痕。依据: outline-ch34:§3.4
- [P3] §3.2 — `cttyline`/`cttybaud` 一处先说 C 另写 kinfo 专用字段并把记录追加进 `param_buf`、Rust 只留普通记录，后又说「两边都作为普通记录写进 `param_buf`」，没有明说两侧 `GET_MONPARAMS` 字节相同。最小修法：第二句补「差异只在 C 的 kinfo 专用字段」。依据: outline-ch34:§3.2
- [P3] §4.2 — 四类容量上限里 `SIDE_CAP` 只出现名字，全篇没有数值或定义落点（另三个能在分区/落地区表里对上）。最小修法：给值或一句定义处。依据: outline-ch34:§4.2
- 未落地前置: §3.4/§4.5 的 PML4/PDPT/PD/PT、TTBR0/TTBR1、satp/Sv39 L2 与 BKL 都是首次出现即使用，本章切片内没有全称或一句定义；读者若未在 Ch1–Ch2 见过这些名，会在这里掉线。

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:pre
- §3.2 OK — outline-ch34:§3.2, code:§Ch1. 核心抽象
- §3.3 OK — outline-ch34:§3.3, fact:fact#F5
- §3.4 OPEN — 依据: outline-ch34:§3.4（正文与大纲的 D-I3 口径相反）
- §3.5 OK — outline-ch34:§3.5, code:§Ch4. 衔接声明
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2, fact:fact#F4
- §4.3 OK — outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — outline-ch34:§4.5, code:§Ch1. 核心抽象
- §4.6 OK — outline-ch34:§4.6, code:§Ch3. 决策清单
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 依赖图: §3 的引入顺序是类型分工（§3.2）→ 内存表与来源（§3.3）→ 分配器换手（§3.4）→ 取件抽象（§3.5）→ 路径分组（§3.6）→ 门链（§3.7）→ 失败对照（§3.8），前向引用都带「见 §…」，依赖顺序成立。
- 工作记忆: §3.2 同时压入四个类型、23 个退场字段、10 个现役语义字段、10 条参数分歧与两份 wire 表，是全篇密度最高处；五行主线和「第一次读可以只跟这五行」的提示是有效的减负装置。
- 三架构: §3.3 与 §3.6 都有「实现各异、语义同一」的原句；§3.4 的寄存器对齐表后写「三支走同一个 trait 方法」，实质是同一语义，只是没有再点原句。
- 构件声明: Ch3 有小结与 §3.8 失败对照；Ch4 有小结、无失败对照，§4.3A 的「失败覆盖」是验证手段表并在正文自述不是 §3.8 的不变量失败对照，三项与大纲声明一致。
- 章末掌握物: §3.8 的小结回收四决策与四类反例，§4.9 的小结回收五路径、六落地区与两条接收路径，两章都有章末掌握物。

SUBAGENT WORK END
