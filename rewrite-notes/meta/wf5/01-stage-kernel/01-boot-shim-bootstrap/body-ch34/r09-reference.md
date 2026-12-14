<!-- wf5 {"body_sha": "31d38e67aca1acfbc07216d38cfcfd01a1f1690a3dc3e4aaac4a174b72839add", "commit": "62e2495f1c97d92ba65b06bdeb7b149abd2c12a4", "dispatch": "ses_wf501bootbodych309refere975ad581e9ac", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r09-3054e148/artifact/body-ch34-0f823595.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r09-3054e148/reference.prompt.md": 1.0}, "role": "reference", "round": "r09", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §3.2 — 22 字段台账自称逐个列出去向，但同段写明了 `vir_kern_start` 已随载荷收窄删除，台账里却没有这一行，读者按字段名查不到去向，22 的计数也无法核对。 — 在台账补 `vir_kern_start` 一行（接管者写 `kern_virt_base` 或无接收侧字段），或在该句注明它不在 22 字段口径内。 — 依据: outline-ch34:§3.2, code:§Ch1. 核心抽象
- [P3] §4.3 — “失败覆盖见 §4.3A”指向的是直核辅助面的覆盖表，而本段讲的是文件路径的 `load_boot_modules_into`，读者顺着指路找不到对应的覆盖手段。 — 把指路限定为直核面的覆盖，或改指本节列出的宿主测试与 §4.2 动作表的失手列。 — 依据: outline-ch34:§4.3

## Verdicts
- §3 OK — 依据: outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — 依据: outline-ch34:§3.1, code:§Ch4. 衔接声明
- §3.2 RESOLVED — F-2fb9f0abe491 — "四条设计侧不变量先在这里定名"
- §3.2 OPEN — 22 字段台账缺 `vir_kern_start` 行 — 依据: outline-ch34:§3.2, code:§Ch1. 核心抽象
- §3.3 OK — 依据: outline-ch34:§3.3, fact:fact#F5
- §3.4 OK — 依据: outline-ch34:§3.4, fact:fact#F5
- §3.5 OK — 依据: outline-ch34:§3.5
- §3.6 OK — 依据: outline-ch34:§3.6
- §3.7 OK — 依据: outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — 依据: outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — 依据: outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — 依据: outline-ch34:§4.1
- §4.2 OK — 依据: outline-ch34:§4.2
- §4.3 OK — 依据: outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 依据: outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.4 OK — 依据: outline-ch34:§4.4
- §4.5 OK — 依据: outline-ch34:§4.5
- §4.6 OK — 依据: outline-ch34:§4.6
- §4.7 OK — 依据: outline-ch34:§4.7, fact:fact#F2
- §4.8 OK — 依据: outline-ch34:§4.8
- §4.9 OK — 依据: outline-ch34:§4.9

## Probes
- 缺数字: §3.2.3.1 的分区表只给「容量 × 元素宽度」，没有给每个分区的字节合计；核对偏移（如 memmap 2304 = 256 + 128×16）要读者自己乘。
- 回读: §4.4.1 的同名六道门表要回看 §3.7 的门链表才完整；两处分工是 §3.7 讲顺序、§4.4.1 补细节。
- 结构判定: 查类型去 §3.2.1 首表、查字段去向去同节 22 字段表、查容量去 §4.5，三处就能回答多数速查问题，不必进第 4 章。
- 可删句: §3.2.1 的「已删字段的去向见本节上方的 22 字段表」与下一段「上表列 22 个退场字段的去向……」连续两句同指一表。

SUBAGENT WORK END
