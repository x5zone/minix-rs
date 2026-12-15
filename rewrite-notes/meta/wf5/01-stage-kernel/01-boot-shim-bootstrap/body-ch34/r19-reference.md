<!-- wf5 {"body_sha": "94ba3ed1e56ea4d22a0c54f577fec19cecb6a9489880551f98249ed1ed5c4619", "commit": "9e7859fd7581080b3fe08f2e0c6a3fbe5b36b819", "dispatch": "ses_wf501bootbodych319refereab447198ff6f", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r19-7a22b563/artifact/body-ch34-1fd5047d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r19-7a22b563/reference.prompt.md": 1.0}, "role": "reference", "round": "r19", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P1] §4 — Ch4 章首缺大纲承诺的五路径主干表，读者查任一路径（尤其 riscv64 U-Boot shim 与两条直核面）的完整序列须在 §4.1/§4.2/§4.3A/§4.6 间拼合，§4.1 表也自述“按入口列，不是按五条路径逐行对应” — 在 Ch4 章首（§4.1 前）补回大纲的五路径表（入口/取件与准备/交接/结束与异常），或并入 §4.1 并逐路径成行 — 依据: outline-ch34:§Ch4 大纲（实现）, outline-ch34:§4.1, outline-ch34:§4.2
- [P3] §4.1 — 两处指路失准：“入口参数见 §4.4 的 `memmap` 行（`a0`/`a1` 的来源在那里给出）”但 §4.4 只补 `a1`、不解释 `a0`；“主表十条加表外两处参数分歧是节内局部编号”的参数表实际在 §3.2.2 而非本节 — 改为“`a0` 见本段、`a1` 见 §4.4 `memmap` 行”并把参数表明确回指 §3.2.2 — 依据: §4.1, §4.4, outline-ch34:§4.1
- [P3] §3.5 — “测试衔接”“单实现 trait 既不是衔接”是按禁用词替换后留下的生硬说法，读者难以还原“测试注入点/扩展点”之意 — 改为“测试接口（测试注入点）”与“既不是扩展点” — 依据: outline-ch34:§3.5

## Verdicts
- §3 OK — 对照: §3, outline-ch34:§Ch3 大纲（设计决策）
- §3.1 OK — 对照: outline-ch34:§3.1, fact:fact#F4
- §3.2 OK — 对照: outline-ch34:§3.2
- §3.3 OK — 对照: outline-ch34:§3.3, fact:fact#F5
- §3.4 OK — 对照: outline-ch34:§3.4
- §3.5 OK — 对照: outline-ch34:§3.5
- §3.6 OK — 对照: outline-ch34:§3.6, fact:fact#F3
- §3.7 OK — 对照: outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — 对照: outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OPEN — 依据: outline-ch34:§Ch4 大纲（实现）, outline-ch34:§4.1, outline-ch34:§4.2
- §4.1 OK — 对照: outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — 对照: outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 OK — 对照: outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — 对照: outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — 对照: outline-ch34:§4.5, code:§Ch3. 决策清单
- §4.6 OK — 对照: outline-ch34:§4.6, code:§Ch2. 四条不变量
- §4.7 OK — 对照: outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — 对照: outline-ch34:§4.8
- §4.9 OK — 对照: outline-ch34:§4.9

## Probes
- 缺数字: §4.5 `VmBootHandoff.deducted` 的容量 47 只给上限未给推导，同段其余容量均有依据
- 回读: 查 §4.2 动作 9 的 bootstrap 语义需回 §3.4.1，正文已就地补注；查 §4.3 防线 A–D 定义需从 §4.1 往下翻到本节
- 结构判定: 各节都有就地表格可速查（wire 偏移、六落地区、bump 偏移、C/Rust 对照），唯一缺的是 Ch4 章首五路径总索引

SUBAGENT WORK END
