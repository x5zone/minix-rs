<!-- wf5 {"body_sha": "818e1314b1bee7319bb8e83904e39adf39752072b4fd89393cfd5286c7dbbe1a", "commit": "e591782b97a5a0be748c17b73426175a43a0bfe9", "dispatch": "ses_wf501bootbodych307beginnb2c372d4d358", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r07-96c4ff36/artifact/body-ch34-dd11c06d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r07-96c4ff36/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r07", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §3.4 — §3.4.1 的「envelope 从 184 缩到 160」与 §3.2.3.1 的「信封 `BootHandoffV1` 固定 128 B」（当前 v10）并列出现，没有说明两个数字属于不同 wire 版本，读者会以为其中一个写错。 — 在该句补版本括注，如「（v8 时的信封；当前 v10 为 128 B，见 §3.2.3.1）」。 — 依据: outline-ch34:§3.4
- [P3] §4.7 — 同一组设计侧不变量在 §3 全篇叫「设计侧 I1–I4」，到 §4.7 突然改叫「设计侧 D-I1–D-I4」，读者要猜是不是新的一组。 — 把 §4.7 的「D-I1–D-I4」改回「设计侧 I1–I4」，或首次出现处写「设计侧 I1–I4（D-I1–D-I4）」。 — 依据: outline-ch34:§4.7
- [P3] §3.2 — 「维度一：通道形态（交接怎么送到接收方）随交接形态变」里「通道形态」与「交接形态」几乎同义，句子读起来像循环定义。 — 改成具体说法：「通道形态随引导形态变：三条 v1 路径走跨镜像跳转，两个直核面走同镜像内调用」。 — 依据: outline-ch34:§3.2

## Verdicts
- §3 OK — 四个问题、类型边界与编号契约齐全；对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F4：换代只讲项目侧，C 侧 Multiboot/bootargs 边界保留。
- §3.2 OK — 三份数据、四类型、字段台账、wire 布局齐全；对照 outline-ch34:§3.2、code:§Ch1. 核心抽象
- §3.3 OK — 两表语义、来源记录、权威过滤与三架构对照齐全（设计侧 I2）；对照 outline-ch34:§3.3、code:§Ch2. 四条不变量
- §3.4 OK — 对照 outline-ch34:§3.4：bootstrap 区间删除、分配器换手时间线、借槽退场都讲到。
- §3.5 OK — 对照 outline-ch34:§3.5：FileLoader/FileBytes 与依赖方向齐全。
- §3.6 OK — 3+2 分组与「实现各异、语义同一」都在（P-6）；对照 outline-ch34:§3.6、code:§Ch3. 决策清单
- §3.7 OK — 门链分层、两条路径与错误落点齐全（设计侧 I4）；对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8：四类反例与小结齐全。
- §4 OK — 阅读顺序与五路径索引成立；对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1：入口表、寄存器约定、建根五步、U-Boot 准备段齐全。
- §4.2 OK — 对照 outline-ch34:§4.2：九动作、产出/归属/失手与顺序硬边界齐全。
- §4.3 OK — 对照 outline-ch34:§4.3：取件/装载解耦、模块长度裁剪、生产/测试分界齐全。
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖：四步准备段与覆盖表齐全。
- §4.4 OK — 对照 outline-ch34:§4.4：发送视图、两条接收构造、字段来源与校验层次齐全。
- §4.5 OK — 对照 outline-ch34:§4.5：六个落地区、名字池与容量依据齐全。
- §4.6 OK — 对照 outline-ch34:§4.6：arena 生命周期、换手与跳转探针齐全。
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1、fact:fact#F2：C 接收点与不变量对照齐全。
- §4.8 OK — 对照 outline-ch34:§4.8：概念入口与 01/02 边界成立。
- §4.9 OK — 归属四组与小结齐全；对照 outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 未读懂处: §4.5 的「BKL/SMP」缩写在本章切片内没有展开；按前篇已定义处理，未阻断续读。
- 回读: §3.2 的「通道形态……随交接形态变」读了两遍才确定说的是跨镜像/直核两种通道（已记 P3）。
- 结构判定: Ch3 的失败对照在 §3.8 收口、Ch4 的收束在 §4.9；两章各有小结，按段读得下去。

SUBAGENT WORK END
