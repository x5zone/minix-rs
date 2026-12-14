<!-- wf5 {"body_sha": "ffceef0575a735949e803929189202844df4eeb6b40eacec3131281e870297c2", "commit": "0d1a237fc0cf051cc67a720e1d8d802c9941f36a", "dispatch": "ses_wf501bootbodych308editor90d46fdc11fb", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r08-14915c16/artifact/body-ch34-756420ef.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r08-14915c16/editor.prompt.md": 1.0}, "role": "editor", "round": "r08", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P1] §3.2 — 文档标题承诺「四条不变量」，§3.2 开头也写「定义见 §3.2.1」，但 §3.2.1 只给四类型分工与字段台账，从未定名 D-I1–D-I4；§3.3/§3.7/§3.8 已按号引用，读者只能从上下文拼定义，四个名字迟至 §4.7 才凑齐。 — 在 §3.2.1 开头补四行定名（D-I1 值可跨镜像、D-I2 来源可追溯、D-I3 所有权明确、D-I4 校验先于消费），后文按号引用。 — 依据: outline-ch34:§3.2
- [P3] §3.2 — 三处指路仍指向 22 字段去向表的旧位置：§3.2.1 末行「逐个去向见 §3.2.2」、§3.2.2 开头「见下表与 §3.4」与「下表列 22 个退场字段的去向」；该表现在在 §3.2.1。 — 三处统一改为「见 §3.2.1 的表」。
- [P3] §3.2 — [struct KernelInfo](os/libs/minix-boot/src/kernel_info.rs) 的可见文本带类型关键字与空格；D-002/D-132 要求可见文本只写符号名、不带空格。 — 改为 [KernelInfo](os/libs/minix-boot/src/kernel_info.rs)。
- [P3] §3.1 — 同一分组既写「生产链」又写「产线」（全文 8 处「产线」），大纲与设计只用「生产链」。 — 全文统一为「生产链」。 — 依据: outline-ch34:§3.6
- [P3] §3.5 — [trait FileLoader](os/boot-shim/src/loader.rs) 的可见文本带 trait 与空格。 — 改为 [FileLoader](os/boot-shim/src/loader.rs)。
- [P3] §4.7 — 表首行锚点 [multiboot_init](minix3/minix/kernel/arch/i386/head.S) 不可解析（anchor-zero-check: 1/65）；fact#F1 说明 .S 标签由汇编器定义、锚点应取文件级。 — 改为 [head.S](minix3/minix/kernel/arch/i386/head.S)，`multiboot_init` 放到可见文本外。 — 依据: fact:fact#F1

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4, code:§Ch3. 决策清单
- §3.2 OPEN — 依据: outline-ch34:§3.2
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 OK — outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch1. 核心抽象, code:§Ch4. 衔接声明
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6, code:§Ch3. 决策清单
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 可删句: §4 第 503 行「表中列数对齐，便于按行核对」是格式说明，删去不影响语义。
- 结构判定: Ch3 按设计章判（类型取舍、备选否决、四类失败对照齐）；Ch4 按实现章判（必要代码、落地区、门与失败类齐）；构件声明逐章对上。
- 超载段落: §3.4.2 第 311 行一段连讲六件事，§4.6 第 803 行次之；句子可顺读，本轮不判级。
- 取证腔: §3.2.4 的真机读数带 [观测]/[预防性不变量] 标注，是设计依据，不是过程痕迹。

SUBAGENT WORK END
