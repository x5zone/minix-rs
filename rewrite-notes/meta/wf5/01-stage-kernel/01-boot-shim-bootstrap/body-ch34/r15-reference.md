<!-- wf5 {"body_sha": "aef3b31a1f329c70f73d3f0b8a5ca67d59003f531568f92920f4f0de2cb448ac", "commit": "f72514296d1f5c6e3b3d77ad328a97590a23a25e", "dispatch": "ses_wf501bootbodych315refere3e30b05b31ed", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r15-d6a1b4c1/artifact/body-ch34-35b659f2.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r15-d6a1b4c1/reference.prompt.md": 1.0}, "role": "reference", "round": "r15", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P2] §3.3 — `SourceRecord` 身份组只写 `id` 是 `local_source` 的 72 B wire 别名，漏掉 wire 解码拒绝 `id != local_source` 的判定，读者无从知道不匹配时是 fail-closed 而不是取其一。 — 在身份组行补一句「wire 解码拒绝 `id != local_source`；语义身份只用 `(input_object, local_source)`」。 — 依据: outline-ch34:§3.3, code:§Ch3. 决策清单
- [P3] §3.4 — §3.4.1 写「早期版本大小不在代码冻结断言内，见 §3.2.3.1」，但 §3.2.3.1 只有当前 v10 布局与升版纪律，没有早期版本大小，指路落空。 — 删掉该指路，或改指 §3.2.3 的版本语义。
- [P3] §4.5 — 容量权威表里 `BOOT_MODULE_NAME_STORE` 只写「16（每槽）」，不写槽数 12，算名字池总容量必须回 §3.5.1。 — 容量格写成「12 × 16 B（每槽 16 B）」。
- [P3] §4.9 — 归属只以分组示例呈现，缺大纲要求的显式归章判据（载荷形状/来源覆盖/成对门归 01，纯映射与页表归 02，`cstart`/`kmain` 之后归 03）。 — 在小结前补这一句判据。

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch1. 核心抽象
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OK — outline-ch34:§3.2, code:§Ch3. 决策清单
- §3.3 OPEN — 依据: outline-ch34:§3.3, code:§Ch3. 决策清单
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2, code:§Ch4. 衔接声明
- §4.3 OK — outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — outline-ch34:§4.5, code:§Ch4. 衔接声明
- §4.6 OK — outline-ch34:§4.6, code:§Ch4. 衔接声明
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1, fact:fact#F2
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 缺数字: §4.3A 覆盖表写「bump 池重叠（两条 halt 分支）」却没有点名是哪两条分支，读者无法从本章定位到具体的两处 assert。
- 回读: §4.4.1 的六道门判据在 §3.7 的表里，本节只补窗口上限、共享校验体与 strict 模块名核对；跳读到 §4.4.1 时要回 §3.7。
- 回读: §4.5 的 `BOOT_MODULE_NAME_STORE` 只给每槽 16 B，槽数 12 在 §3.5.1（或 §3.2.3.1 的 boot_modules 分区），查总容量要跨两节。
- 结构判定: 容量、偏移、常量与门链都有表可查，多数小节一跳内能查到主表；缺口集中在少数计数与子项清单。

SUBAGENT WORK END
