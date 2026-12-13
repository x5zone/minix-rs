<!-- wf5 {"body_sha": "290045f71ebc8da337c388a44dc49ad11b17f6dc3e5e512c6943fb6530e64861", "commit": "f77aad53c98733db6d640f2c7513a5597ef95ef2", "dispatch": "ses_wf501bootbodych305refere47e09d6e042d", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r05-17d0174c/artifact/body-ch34-7b263105.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r05-17d0174c/reference.prompt.md": 1.0}, "role": "reference", "round": "r05", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §3.2 — 「两种通道形态…的定义见 §4.1」指向的 §4.1 只给入口表与寄存器约定，没有给这两个形态下定义，读者按指针找不到答案。 — 改成指向 §3.6 的路径分组与 §4.4 的两条接收构造，或删掉这个指针。 — 依据: §3.2, outline-ch34:§3.2
- [P3] §4.1 — 「直核面的入口参数见 §4.4」只兑现一半：§4.4 的来源表给了 `a1`/`DTB_PA`，但 `a0` 是 boot hart id 这一项全文只在本句出现。 — 在 §4.4 的直核路径补 `a0`，或把指针改成「入口寄存器见本节，§4.4 只列 DTB 来源」。 — 依据: §4.1, outline-ch34:§4.1
- [P3] §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 — 本节标题与表都在讲「失败覆盖」，却没有像大纲要求那样说明它是验证手段、不是 §3.8 的不变量失败对照。 — 表前补一句「失败覆盖指验证手段，不是 §3.8 的失败对照；失败形态见 §3.8」。 — 依据: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- [P3] §4.6 — 「本架构委托壳」全文仅此一处且无定义，读者无法确定它指哪个入口。 — 换成具体的架构分发入口函数名，或加一句定义。 — 依据: §4.6, outline-ch34:§4.6

## Verdicts
- §3 OK — §3, outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — §3.1, outline-ch34:§3.1, fact:fact#F4
- §3.2 OK — §3.2, outline-ch34:§3.2, code:§Ch1. 核心抽象
- §3.3 OK — §3.3, outline-ch34:§3.3, fact:fact#F5
- §3.4 OK — §3.4, outline-ch34:§3.4
- §3.5 OK — §3.5, outline-ch34:§3.5
- §3.6 OK — §3.6, outline-ch34:§3.6
- §3.7 OK — §3.7, outline-ch34:§3.7
- §3.8 OK — §3.8, outline-ch34:§3.8
- §4 OK — §4, outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — §4.1, outline-ch34:§4.1
- §4.2 OK — §4.2, outline-ch34:§4.2
- §4.3 OK — §4.3, outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — §4.4, outline-ch34:§4.4
- §4.5 OK — §4.5, outline-ch34:§4.5
- §4.6 OK — §4.6, outline-ch34:§4.6
- §4.7 OK — §4.7, outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — §4.8, outline-ch34:§4.8
- §4.9 OK — §4.9, outline-ch34:§4.9

## Probes
- 缺数字: §3.4.1 只给 v8 的 envelope 184→160，没给现行 v10 的 128 B（§3.2.3.1），读者无法判断 160 是否现值。
- 回读: §3.2.2 的 22 字段退场表有三处依据写「同上」/「同上一行」，速查时必须回读上一行。
- 结构判定: §4.4 是全章最长小节（约 87 行），栈顶三义与门链细节混排；冷读可通，速查要靠节内搜索。

SUBAGENT WORK END
