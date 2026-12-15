<!-- wf5 {"body_sha": "e46597f451c53caed4a7c2541dd36a9151dbdc1188900362cfb4c3085a75a982", "commit": "9e7859fd7581080b3fe08f2e0c6a3fbe5b36b819", "dispatch": "ses_wf501bootbodych319instru7fe963aa681a", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r19-7a22b563/artifact/body-ch34-1fd5047d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r19-7a22b563/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r19", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P3] §3.4 — 上一轮换名后两处括注成了同义反复：首段写「`freepde_start`（即 `freepde_start` 在 wire/`KernelInfo` 侧的字段名）」，§3.4.3 首句写「C 的 `freepde_start`（即 wire/`KernelInfo` 侧的 `freepde_start`）」，只是把名字再说一遍，也未点明该字段已删除。最小修法：两处括注改成「wire/`KernelInfo` 侧同名字段，已删除」，或直接删去括注。依据: outline-ch34:§3.4
- [P3] §4.1 — 交叉引用成环：§4.1 说直核面 `a0`/`a1` 的来源「见 §4.4 的 `memmap` 行」，而 §4.4 该行又写「入口寄存器携带的 DTB 物理地址，见 §4.1」，读者按任一条都找不到来源。最小修法：§4.1 直接给出来源并删去「来源在那里给出」的承诺，保留 §4.4 到 §4.1 的单向回指。依据: outline-ch34:§4.1

## Verdicts
- §3 OK — 对照: outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — 对照: outline-ch34:§3.1, fact:fact#F4
- §3.2 OK — 对照: outline-ch34:§3.2, code:§Ch1. 核心抽象
- §3.3 OK — 对照: outline-ch34:§3.3, fact:fact#F5
- §3.4 RESOLVED — F-42819cdd2c5d — "同版本删除的 `freepde_start` 再释放 8 字节"
- §3.5 OK — 对照: outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — 对照: outline-ch34:§3.6, fact:fact#F3
- §3.7 OK — 对照: outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — 对照: outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — 对照: outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — 对照: outline-ch34:§4.1, fact:fact#F4
- §4.2 OK — 对照: outline-ch34:§4.2
- §4.3 OK — 对照: outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — 对照: outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — 对照: outline-ch34:§4.5
- §4.6 OK — 对照: outline-ch34:§4.6, code:§Ch2. 四条不变量
- §4.7 OK — 对照: outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — 对照: outline-ch34:§4.8
- §4.9 OK — 对照: outline-ch34:§4.9

## Probes
- 未落地前置: §3.3 先把 `land_and_store` 当作接收侧统一落点，而它的单切片助手与同址跳过语义到 §4.5 才展开。
- 三架构判定: §3.3 与 §3.6 明写「语义同一」；§3.4.3 以「三支走同一个 trait 方法」、§4.1 以「三条 v1 路径都只传 arena 基址一个数」点明共同语义，未停留在并列机制。
- 结构判定: 构件声明核对通过：Ch3 的小结与失败对照都在 §3.8，Ch4 小结在 §4.9；§4.3A 是验证覆盖表，没有在 Ch4 以别名为「失败对照」保留其功能。
- 工作记忆: §4.1 把跨节编号收成 Step 0–4、UEFI 动作 1–9、防线 A–D 三套，判定步与参数十条明确为节内局部编号，负荷可控。
- 回读: §3.4 开头的三条结论与「三个问题」并非一一对应，回读后确认三条是跨问题的共同判断，正文按小节展开，不构成悬空承诺。

SUBAGENT WORK END
