<!-- wf5 {"body_sha": "24b72f797647a16d1a7e476cfab54bdbb80f5cd7e8b35667424434b54602b570", "commit": "7b1e6c9da1cf9aa2e98ebc1b1602258dbcd51486", "dispatch": "ses_wf501bootbodych313beginna1d919c04798", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r13-75f91801/artifact/body-ch34-dc72a4e6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r13-75f91801/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r13", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §3.2 — 「wire」在 §3.1/§3.2 首次出现时没有一句释义，读者只能从上下文猜它是跨镜像的字节表示。 — 在 §3.2.3 首次完整介绍协议时补一句「wire 指跨镜像的固定宽度字节表示」。 — 依据: outline-ch34:§3.2、code:§Ch1. 核心抽象
- [P3] §3.2 — §3.2.1 说「这四个字段在 KernelInfo 侧上浮为常量/构建身份」，同段又说 KernelInfo 的语义载荷只有 10 个字段，读者会以为这四个字段在 KernelInfo 里。 — 改成「这四个字段由接收侧取常量/构建身份，不在 KernelInfo 结构里」。 — 依据: outline-ch34:§3.2、code:§Ch1. 核心抽象
- [P3] §4.2 — §4.2.1 的 `AMBIGUOUS` 定义只说「两套官方文本」，读者无法还原是哪两套。 — 点名「UEFI 2.10/2.11 PDF 表」与「规范仓库/EDK2」两支。 — 依据: outline-ch34:§4.2、code:§Ch4. 衔接声明
- [P2] §4.5 — §4.5 一处说 `store_kernel_info`「对同址的 v1 切片跳过拷贝」，下一段又说「第二次调用 … 直接 panic，不是同址 no-op」，初学者会读成互相矛盾。 — 把前一句限定为「一次调用内部 `land_slice` 的同址跳过」，并点明第二次调用在守卫处 panic。 — 依据: outline-ch34:§4.6、code:§Ch3. 决策清单
- [P3] §4.6 — 「`resume_boot_pt_alloc`（…括注…）`(scalars.bump_base, …)`」把括注与实参表相邻写成两组括号，第一遍读像两个调用。 — 把括注移到句末或用破折号隔开。 — 依据: outline-ch34:§4.6、code:§Ch3. 决策清单

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1、code:§Ch1. 核心抽象
- §3.2 OK — outline-ch34:§3.2、code:§Ch2. 四条不变量
- §3.3 OK — outline-ch34:§3.3、fact:fact#F5
- §3.4 OK — outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5、code:§Ch1. 核心抽象
- §3.6 OK — outline-ch34:§3.6、code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2、code:§Ch4. 衔接声明
- §4.3 OK — outline-ch34:§4.3、fact:fact#F3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OPEN — 依据: outline-ch34:§4.5、code:§Ch2. 四条不变量
- §4.6 OK — outline-ch34:§4.6、code:§Ch3. 决策清单
- §4.7 OK — outline-ch34:§4.7、fact:fact#F1
- §4.8 OK — outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 未读懂处: §4.4 `kern_stack_top` 与 `kernel_boot_stack_top` 的上界「2 MiB − 16」没有推导，读者要自己补「2 MiB 对齐 + 16 字节栈顶对齐」。
- 回读: §4.5 名字池一段（直核 15 字节截断 vs v1 至多 16 字节）读了两遍才分清两条路径的差异。
- 回读: §3.2 开头「与后文的两条接收构造路径不是同一层分类」在 §3.6/§4.4 的术语出现前先做分类澄清，第一遍没有对照对象。
- 结构判定: Ch3 从类型/字段到内存表、区间、取件、路径分组、门链、失败对照主线可跟；Ch4 从入口到 UEFI、取件、直核、视图与落地区、换手、C 对照、DM、边界顺序清楚。

SUBAGENT WORK END
