<!-- wf5 {"body_sha": "434a8c541377bfa46199f3ba6f4874535a359bba99ce10c457e78e898e874094", "commit": "9487d7c56f3f316460bfecb76995cde33b389224", "dispatch": "ses_wf501bootbodych503instrud43fc0921704", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r03-271ab846/artifact/body-ch5-19a2b48a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r03-271ab846/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch5": "abc999355b749c5895b4c365636b656bf503039fed385f03d3a2f8fc76e11d66"}} -->
## Findings

- [P3] §5.1 — 矩阵「断言」列有一行只写 `assert_ne!`、五行只写 `should_panic`，读者看不出比较对象与期望的 panic 文案。 — 最小修法：前者补成实际比较式，后者写成 `should_panic("<期望文案>")`（五条文案见各测试）。 — 依据: §5.1, code:§Ch2. 四条不变量
- [P3] §5.6 — “宿主没有 UEFI/OpenSBI”字面不成立：开发机本身可能就在 UEFI 上，真正不成立的是宿主测试进程不经过固件交接。 — 最小修法：改为「宿主测试不经过 UEFI/OpenSBI 的固件交接」。 — 依据: §5.2

## Verdicts

- §5 OK — outline-ch5:§本质 / 大纲原则, outline-ch5:§构件声明
- §5.1 OK — outline-ch5:§5.1, code:§Ch2. 四条不变量
- §5.2 OK — outline-ch5:§5.2, code:§Ch2. 四条不变量
- §5.3 OK — outline-ch5:§5.3, code:§Ch2. 四条不变量
- §5.4 OK — outline-ch5:§5.4, code:§Ch4. 衔接声明
- §5.5 OK — outline-ch5:§5.5, code:§Ch4. 衔接声明
- §5.6 OK — outline-ch5:§5.6, code:§Ch3. 决策清单

## Probes

- 新概念: I1–I4（设计侧）、三层证据（宿主测试／编译期跨目标断言／真机门）、source-order pin、缺口四态（未测／已证明不可测／仅静态可证／已关闭）、三类无效测试反例；都在 §5.1–§5.6 按依赖顺序出现。
- 依赖图: §5 开场 → §5.1 不变量→证据矩阵 → §5.2 证据按执行位置分层 → §5.3 矩阵未覆盖的证明问题 → §5.4 真机门链 → §5.5 缺口四态与关闭证据 → §5.6 无效证据反例 → 小结。
- 节序建议: 保持大纲顺序；§5.1 对三层证据的前向引用已点名 §5.2，可接受。若想再降负荷，只需在 §5.1 表前加一句预告，不必换序。
- 工作记忆负荷: 峰值在 §5.1 的十五行矩阵与 §5.3 的示范段；矩阵先有四条 bullet 打底，示范段则一段串完现有覆盖、新断言对象与失败条件。
- 回读: §5.3 示范段第一遍容易漏掉「按种类按页外扩」与「含未对齐」两个限定。
- 悬空概念: 章内未定义的 arena、pair、bump 池、authority 都回指前章，本章没有提了不再用的幽灵概念。
- 未落地前置: 无（I1–I4、wire、宿主／真机边界都在 §5.1–§5.2 章内交代，其余术语回指前章）。
- 结构判定: 六节齐全且与大纲同序；「失败对照」声明为无，§5.6 是测试反例而非设计失败对照，未违规；小结在场。

SUBAGENT WORK END
