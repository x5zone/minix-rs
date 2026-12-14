<!-- wf5 {"body_sha": "0a5ec4b852c1e3d17dc55d6ff0dcbb36f9b42e7a179dd5ce4d5d741dd3b2f878", "commit": "fc8ec35ec275b4fd3a7654cd90da619af386c715", "dispatch": "ses_wf501bootbodych306editor779a5bc55cf9", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r06-a33dd1e9/artifact/body-ch34-823c8c83.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r06-a33dd1e9/editor.prompt.md": 1.0}, "role": "editor", "round": "r06", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P1] §4.7 — 大纲要求的两组不变量对位被压成一条未标注编号来源的混合清单：首项「复制先于使用」是接收侧 I1，设计侧 I1（值可跨镜像/wire 形状，C 无对应）与接收侧 I2–I4 都没有出现。 — 按大纲改成两组：接收侧 I1–I4 各一句 C 对应；设计侧 D-I1 单列「C 无对应」，D-I2/D-I3/D-I4 各对一句。 — 依据: outline-ch34:§4.7, code:§Ch4. 衔接声明
- [P2] §3.2 — §3.2.2.1 用「大纲明确要求、正文需单独点名」交代写法，`cttyline`/`cttybaud` 的处置与 §3.2.2 逐句重复；§3.2.2 另有三句同义的字段计数说明和「见 §3.2.2 的下表」自指。 — 删去写作过程半句与重复计数（压成一句），ctty 处置只留一处，自指改「见下表」。 — 依据: outline-ch34:§3.2
- [P3] §3.4 — 「先写死为 `(0, 0)`、最终整个删除」「先是被保留成 `Option<usize>`……那一步的教训值得留一句」把提交史与写作决定带进正文。 — 直接给取舍判据，删掉提交史括注与「值得留一句」。 — 依据: outline-ch34:§3.4
- [P3] §3.5 — 「（作者裁决：保留显式 `FileBytes`）」是作者过程括注，前文理由已经说清。 — 删去括注。 — 依据: outline-ch34:§3.5

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch1. 核心抽象
- §3.1 OK — 对照 outline-ch34:§3.1、code:§Ch4. 衔接声明、fact:fact#F4
- §3.2 OPEN — 依据: outline-ch34:§3.2
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch1. 核心抽象、fact:fact#F5
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch3. 决策清单、fact:fact#F3
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.2 OK — 对照 outline-ch34:§4.2、code:§Ch4. 衔接声明
- §4.3 OK — 对照 outline-ch34:§4.3、code:§Ch4. 衔接声明
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OK — 对照 outline-ch34:§4.5、code:§Ch4. 衔接声明
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch3. 决策清单
- §4.7 OPEN — 依据: outline-ch34:§4.7, code:§Ch4. 衔接声明
- §4.8 OK — 对照 outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 可删句: §3.2.2 第 2 段「读表前先分开两套数字…不要求读者做加减法」——三句同义，删到一句。
- 回读: §3.4.1 的「先写死…最终删除」要回读一次才确认说的是提交史。
- 结构判定: Ch3 的取舍与 Ch4 的实现顺序都成立；最重的问题是 §4.7 把两组不变量压成一张混合清单。
- 未读懂处: 单读 §4.6 看不出续游标前是否已跑成对校验，要回看 §3.7/§4.1。

SUBAGENT WORK END
