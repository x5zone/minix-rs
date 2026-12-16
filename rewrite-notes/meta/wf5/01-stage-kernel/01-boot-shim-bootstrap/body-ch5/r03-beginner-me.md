<!-- wf5 {"body_sha": "272f9a4e68c73b6d11e4569d4749f77c65b26e20d740c250702bbb17e8a55b09", "commit": "9487d7c56f3f316460bfecb76995cde33b389224", "dispatch": "ses_wf501bootbodych503beginnd1e7f6999f33", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r03-271ab846/artifact/body-ch5-19a2b48a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r03-271ab846/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch5": "abc999355b749c5895b4c365636b656bf503039fed385f03d3a2f8fc76e11d66"}} -->
## Findings
- [P2] §5.1 — I1 的证据只列了编译期布局断言与两个无指针扫描测试，漏掉设计 D-I1 判据里的「固定宽度 plain round-trip 守卫测试」（代码里是 handoff_v1.rs 的 `di1_wire_plain_fixed_width_round_trip_guard`），读者会以为 I1 没有值往返这一层证据。 — 最小修法：在 §5.1 I1 处补一行或一句，说明它证明各 wire 类型按固定宽度往返后字段值不丢、不证明运行期畸形输入。 — 依据: code:§Ch2. 四条不变量, outline-ch5:§5.1
- [P3] §5.1 — 「断言」列口径不一：同一列混着断言表达式（`!ptrs.contains(&word)`）、测试属性（`should_panic`）、panic 文案（`source records do not cover`）与 helper 名（`authority_has_source_record`），读者分不清每格是代码、文案还是被测对象。 — 最小修法：列名改为「断言 / 判据（表达式、属性或 panic 文案）」，或在表前加一句口径说明。 — 依据: outline-ch5:§5.1
- [P3] §5.2 — 「同 §5.1 该行『不证明什么』列」指代不明：I1 在 §5.1 有两行，读者不知道指哪一行。 — 最小修法：改成「同 §5.1 两行 I1 的『不证明什么』列」或点名具体测试函数。 — 依据: outline-ch5:§5.2
- [P2] §5.3 — 「`pair` 产物序列化后的信封」里的 `pair` 全篇只出现这一次，既没有释义也没有锚点，读者不知道要序列化的是哪个配对产物。 — 最小修法：补一句「`pair` 指 ……」并给锚点，或直接换成完整符号名。 — 依据: outline-ch5:§5.3
- [P3] §5.3 — 「authority 过滤已由 X 与 Y 直接覆盖自由区与保留区」没有说哪个测试对应哪个区，读者只能猜。 — 最小修法：补出对应关系（如「分别覆盖自由区与保留区」）。 — 依据: outline-ch5:§5.3

## Verdicts
- §5 OK — 依据: outline-ch5:§构件声明
- §5.1 OPEN — 依据: code:§Ch2. 四条不变量, outline-ch5:§5.1
- §5.2 OK — 依据: outline-ch5:§5.2, code:§Ch2. 四条不变量
- §5.3 OPEN — 依据: outline-ch5:§5.3
- §5.4 OK — 依据: outline-ch5:§5.4
- §5.5 OK — 依据: outline-ch5:§5.5, code:§Ch4. 衔接声明
- §5.6 OK — 依据: outline-ch5:§5.6

## Probes
- 未读懂处: §5.3 第 59 行 `pair` 产物 — 全篇只此一处，不知道要序列化的是哪个配对产物（已写成 [P2]）。
- 回读: §5.3 示范段一句里叠了三个测试名与四个代码名，读了两遍才拆开。
- 结构判定: §5.1 证据矩阵、§5.2 三层证据、§5.4 门链三张表职责不重叠，没有重复讲解。
- 可删句: 未找到可删句；小结与章首段各说一次「证据边界是独立结论」，首尾呼应不算冗余。

SUBAGENT WORK END
