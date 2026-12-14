<!-- wf5 {"body_sha": "2388fc6e62df848e09e7408d1880d71fa68e32249cdbe4a4a2dd805ba2588fa3", "commit": "fc8ec35ec275b4fd3a7654cd90da619af386c715", "dispatch": "ses_wf501bootbodych306instru4476fc57b668", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r06-a33dd1e9/artifact/body-ch34-823c8c83.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r06-a33dd1e9/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r06", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §3.2 — 3.2.2.1 表后新增段与「十处」计数脱节：演示代词「这十处」隔着两处补充，且以「大纲明确要求」作理由，属过程元注释 — 把两处并入表格或明确标为十条之外，并把理由改为面向读者的事实陈述（如「两处也在 GET_MONPARAMS 上可观察」） — 依据: outline-ch34:§3.2, code:§Ch3. 决策清单
- [P3] §4.1 — 「boot hart id」未加解释，§4.4 又原样复现，非 RISC-V 背景的读者拿不到它指什么 — 首次出现处加一句括注（hart 指 RISC-V 的硬件线程），后文回指即可 — 依据: outline-ch34:§4.1
- [P3] §3.3 — `StartupObjects` 只出现一次且无解释，读者无法判断它是 v10 前的第三个权威来源还是别的类型 — 删去这个名字，或补一句它的身份（v10 前随启动对象传入的权威来源） — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- [P3] §4.9 — 「失败形态归 §3.8：I1 只传指针…」里的 I1–I4 没有「设计侧」限定，与第 1 章 §1.2 的接收侧 I1–I4 同号不同义，违反本章开头的编号契约 — 写成「设计侧 I1–I4」，或在句首加一次限定 — 依据: outline-ch34:§3.8, code:§Ch2. 四条不变量

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, code:§Ch1. 核心抽象
- §3.2 RESOLVED — F-98c0723aa973 — "**前导空白**在 C 的值里保留，Rust 分词时丢弃；**`cttyline`/`cttybaud`** 在 C 有专用字段"
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2, fact:fact#F1
- §4.3 OK — outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 RESOLVED — F-f614a505e059 — "本节“失败覆盖”是验证覆盖：列出各 halt/放行臂由谁验证，不是 §3.8 的不变量失败对照"
- §4.4 OK — outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — outline-ch34:§4.5, code:§Ch4. 衔接声明
- §4.6 OK — outline-ch34:§4.6, code:§Ch3. 决策清单
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 未落地前置: 无（所有前置概念在正文内有定义或回指）
- 概念依赖: 四类型→wire 布局→落地区→门链，正文按此顺序展开，没有先讲下游再补定义
- 结构判定: 构件声明逐项对上：Ch3 有小结与 §3.8 失败对照，Ch4 有小结且无失败对照；§3.3/§3.4.3/§3.6 的三架构段都点明共同语义
- 节序建议: 维持现状：Ch3 按数据→内存→分配器→取件→路径→门链→失败推进，Ch4 与章首阅读顺序一致

SUBAGENT WORK END
