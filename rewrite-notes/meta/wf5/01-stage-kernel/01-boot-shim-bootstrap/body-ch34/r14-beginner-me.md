<!-- wf5 {"body_sha": "5073993bf308431f59b4a6cead0c41c932c0aa8213f99c8bc861164c58762239", "commit": "b35ebc4b177db0132eeb40edd5cebbfa5c79076c", "dispatch": "ses_wf501bootbodych314beginn48b98dd9a90f", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r14-1df52b09/artifact/body-ch34-1ba5cf01.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r14-1df52b09/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r14", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings

- [P1] §4.1 — U-Boot 准备段把「表项路径或槽位越界」全写成读取前 fail-closed，但文件超出 staged 槽位时 `uboot_main.rs` 是截断并串口告警，不是拒收。 — 改为「表项路径越界 fail-closed；文件超出 staged 槽位时按槽位截断并告警」。 — 依据: outline-ch34:§4.1
- [P1] §4.3 — 模块装载只讲了裁剪与生产/测试分界，漏掉「零字节或裁剪后为空的模块在取页前 fail-fast」、P-9 裁剪的 `#[test]` 集成测试（CE-08）与 panic 文案的 `should_panic` 钉住。 — 在 `load_boot_modules_into` 段补这三句。 — 依据: outline-ch34:§4.3, code:§Ch3. 决策清单
- [P3] §3.3 — 「来源审计与权威过滤的语义同一。。地址上限」重复句号。 — 删一个「。」。 — 依据: outline-ch34:§3.3

## Verdicts

- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch1. 核心抽象；章首段与四类型分工成立。
- §3.1 OK — 对照 outline-ch34:§3.1、code:§Ch4. 衔接声明；协议换代与 C 事实边界一致。
- §3.2 OK — 对照 outline-ch34:§3.2、code:§Ch2. 四条不变量；按值交接主线成立。
- §3.3 OK — 对照 outline-ch34:§3.3、fact:fact#F5；两张表与来源记录可跟，仅一处 P3。
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单；bootstrap、换手、借槽三问都作答。
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch4. 衔接声明；取件抽象与依赖方向成立。
- §3.6 OK — 对照 outline-ch34:§3.6；五条路径 3+2 分组与「实现各异、语义同一」已点明。
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量；门链表与「顺序不是互斥」的区分成立。
- §3.8 OK — 对照 outline-ch34:§3.8；四类失败对照与设计侧不变量逐条对位。
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明；实现章按路径展开的结构成立。
- §4.1 OPEN — 依据: outline-ch34:§4.1
- §4.2 OK — 对照 outline-ch34:§4.2；九动作、产出、归属与失手出口齐全。
- §4.3 OPEN — 依据: outline-ch34:§4.3
- §4.3A OK — 对照 outline-ch34:§4.3A；几何、摆件、填表、发布四步与验证覆盖表成立。
- §4.4 OK — 对照 outline-ch34:§4.4；两条构造路径与字段来源表成立。
- §4.5 RESOLVED — F-d009514e7b7d — "首次调用对同址 v1 切片跳过拷贝，不重写名字；再次调用会先命中一次性守卫而 panic"
- §4.6 OK — 对照 outline-ch34:§4.6；arena 生命周期与 bump 游标续接的落点成立。
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1、fact:fact#F2；C 函数对照表与 01/02/03 归属成立。
- §4.8 OK — 对照 outline-ch34:§4.8；概念入口没有越界展开映射机制。
- §4.9 OK — 对照 outline-ch34:§4.9；边界与归属清单成立。

## Probes

- 未读懂处: §3.2.3.1 的 `ENVELOPE_CAP` 256 B 与 128 B 信封的关系，只能从「固定分区从 256 B 起」倒推。
- 回读: §3.2.1 的「接管者」段先说「KernelInfo 侧去向」、又说「不在 KernelInfo 结构里」，要读两遍才分清「被谁消费」与「存在哪个结构」。
- 结构判定: Ch3 先立类型与不变量再按节展开，Ch4 按入口、路径、落地区、边界推进，主线可跟，未出现读不下去的硬断点。

SUBAGENT WORK END
