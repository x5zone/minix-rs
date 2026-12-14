<!-- wf5 {"body_sha": "c5d32e79630605bff999182275632b701b081985272796bdff1048eff2fef4f8", "commit": "f4cc3cc27454603f86327814b9fd45169fc867c9", "dispatch": "ses_wf501bootoutline27instru0383afc07337", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r27-eb4447bd/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r27", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §4.3 — 「学会什么」要求说出 P-9 集成测试的钉住方式与越界夹具，但「代码锚点」只有生产函数与两个 FileLoader 实现，没有任何测试或夹具锚点，读者无法定位这些钉住点。 — 在 §4.3 锚点补上 P-9 集成测试与两个 should_panic 测试（文件:测试名），或把「钉住方式」移到 Ch5 并把本节目标收回到 fail-fast 边界。 — 依据: §4.3, code:§Ch3. 决策清单
- [P3] §Ch4 大纲（实现） — 章首表的 aarch64 UEFI 行用了 `jump_kernel_image_v1`，它在本大纲只出现这一次、也没有锚点，与 §4.1 链上的 `jump_to_kmain` 关系不明。 — 在 §4.1 锚点补 `jump_kernel_image_v1`；若只是同一跳转，改用已锚定的 `jump_to_kmain` 并说明架构差异。 — 依据: §Ch4 大纲（实现）, code:§Ch4. 衔接声明
- [P3] §3.3 — 教学要点连用两个「最后」（先 `id` 别名、再 authority），教学顺序自相矛盾，写正文时无法判断哪一项收尾。 — 把第一个改为「接着」，或合成「先…再…最后…」的单一顺序。 — 依据: §3.3, §本质 / 大纲原则
前置缺口: §4.4 → §4.5（§4.4 已用「各 `.bss` store」与 `land_and_store` 讲接收构造，六区容量与写入者到 §4.5 才展开；正文需在 §4.4 先给一句最小定义，否则该节掌握问法缺前置）

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §本质 / 大纲原则, §01-boot-shim-bootstrap — Ch3&&Ch4 大纲
- §构件声明 OK — §构件声明, §01-boot-shim-bootstrap — Ch3&&Ch4 大纲
- §Ch3 大纲（设计决策） OK — §Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — §3.1, fact:fact#F4
- §3.2 OK — §3.2, code:§Ch3. 决策清单
- §3.3 OK — §3.3, code:§Ch1. 核心抽象, fact:fact#F5
- §3.4 OK — §3.4, code:§Ch2. 四条不变量
- §3.5 OK — §3.5, code:§Ch3. 决策清单
- §3.6 OK — §3.6, code:§Ch3. 决策清单
- §3.7 OK — §3.7, code:§Ch2. 四条不变量
- §3.8 OK — §3.8, code:§Ch2. 四条不变量
- §Ch4 大纲（实现） OK — §Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — §4.1, code:§Ch4. 衔接声明
- §4.2 OK — §4.2, code:§Ch4. 衔接声明
- §4.3 OPEN — 依据: §4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — §4.4, code:§Ch1. 核心抽象
- §4.5 OK — §4.5, code:§Ch1. 核心抽象
- §4.6 OK — §4.6, §本质 / 大纲原则
- §4.7 OK — §4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — §4.8, code:§Ch4. 衔接声明
- §4.9 OK — §4.9, code:§Ch4. 衔接声明
- §审查 OK — §审查, §01-boot-shim-bootstrap — Ch3&&Ch4 大纲

## Probes
- 结构判定: Ch3 的依赖边 §3.1 → §3.2 → §3.3 → §3.4 → §3.7 → §3.8 成立，§3.5 → §3.6 的取件抽象先于路径分组；Ch4 的 §4.1 → §4.2/§4.3/§4.3A → §4.4/§4.5 → §4.6 → §4.7/§4.8/§4.9 成立。
- 回读: 最强结构风险是 §3.2.1 用 authority 回答「为何不合并」而 authority 到 §3.3 才展开；仍成立，因为 §3.2.1 只做最小定义加指针，符合「首次出现只负责认识」。
- 可删句: 无；各节教学要点都指向具体讲法，没有可整句删掉的空话。

SUBAGENT WORK END
