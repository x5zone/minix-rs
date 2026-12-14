<!-- wf5 {"body_sha": "4c2e5c2474797bebd45a5a8e64b4e976fefe51e80343380e41a3d4d7b83ad1e4", "commit": "7b1e6c9da1cf9aa2e98ebc1b1602258dbcd51486", "dispatch": "ses_wf501bootbodych313naviga24a07bc53125", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r13-75f91801/artifact/body-ch34-dc72a4e6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r13-75f91801/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r13", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §3.7 — 正文写「大纲说的“五道”指校验门」，把大纲当成读者可查的指路对象；大纲是中间产物，读者手里没有，这句括注无法解引用。 — 删去该括注，或改写为「这里的『五道』只指校验门，另有一道准备门 `boot_validate_and_prepare`」。 — 依据: outline-ch34:§3.7

## Verdicts
- §3 OK — outline-ch34:§构件声明, outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, code:§Ch3. 决策清单, fact:fact#F4
- §3.2 OK — outline-ch34:§3.2, code:§Ch1. 核心抽象, fact:fact#F1
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量, fact:fact#F5
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单, fact:fact#F3
- §3.7 OPEN — 依据: outline-ch34:§3.7
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§构件声明, outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2
- §4.3 OK — outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — outline-ch34:§4.4, code:§Ch4. 衔接声明
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6, code:§Ch4. 衔接声明
- §4.7 OK — outline-ch34:§4.7, code:§Ch4. 衔接声明, fact:fact#F1
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 跳读点: §3.2.3.1 wire 字节布局（v10）—— 信封 18 个字段与六个分区的偏移、容量集中在一处，其余各节只回指本节。
- 结构判定: Ch3 按「问题→类型→表与来源→分配器→取件→路径→门链→失败对照」收束，Ch4 按「入口链→UEFI→取件→直核准备→收发构造→落地区→换手→C 对照→DM→边界」展开，节序可跳读，章末小结分别落在 §3.8 与 §4.9。

SUBAGENT WORK END
