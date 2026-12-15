<!-- wf5 {"body_sha": "96bf9592134a26777c6bbb2058159d66a593b5368490a49ced5573d7325dc339", "commit": "9759246d49f6220f0487d613a08053811f57ec83", "dispatch": "ses_wf501bootbodych322beginnd8697c60f21c", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r22-d5cb1c0e/artifact/body-ch34-df717afb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r22-d5cb1c0e/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r22", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "6c4e8ea4b6966d420d5131c9449ff4317bd513425e93382c6a68ff809e55fcce"}} -->
## Findings
- [P3] §4.4（§4.4.1 开头） — 「同名六道门（…、`authority_has_source_record`（独立调用只在直核面；v1 严格路径在 `validate_requiring_sources` 内已含同一断言））」把六项清单和例外说明压进同一层括号，第一次读要回读两三遍才能拆开 — 拆成两句：先列六道门，再单独写「`authority_has_source_record` 的独立调用只在直核面；v1 严格路径在 `validate_requiring_sources` 内已含同一断言」 — 依据: outline-ch34:§4.4
- [P3] §3.7（门链表之后） — 「表列六项：五道校验门 + 一道准备门 `boot_validate_and_prepare`；五道指校验门」末句是同义反复，读者会停下来核对「五道」与「六项」的关系 — 删末句，或写成「前五道是校验门，最后一道是准备门」 — 依据: outline-ch34:§3.7
- [P3] §3.4（§3.4.2） — 「顺序反了，Step 0（建根第一步，§4.1）会看到 `boot_alloc_region()` 为 `None`」缺条件词，读起来像在断言现状顺序有错；同节表格里 `Step 0` 首次出现也没有指路 — 改为「若顺序反了（先建根、后续游标），Step 0 会看到…」，并在表格行首次出现处补「（建根第一步，见 §4.1）」 — 依据: outline-ch34:§3.4

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 对照 outline-ch34:§3.1、code:§Ch3. 决策清单、fact:fact#F4
- §3.2 OK — 对照 outline-ch34:§3.2、code:§Ch1. 核心抽象、code:§Ch3. 决策清单
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch2. 四条不变量、code:§Ch3. 决策清单、fact:fact#F5
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单、fact:fact#F5
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单、code:§Ch4. 衔接声明
- §3.6 OK — 对照 outline-ch34:§3.6、code:§Ch3. 决策清单、fact:fact#F3
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量、code:§Ch4. 衔接声明
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1、code:§Ch4. 衔接声明
- §4.2 OK — 对照 outline-ch34:§4.2、code:§Ch4. 衔接声明
- §4.3 OK — 对照 outline-ch34:§4.3、code:§Ch4. 衔接声明、fact:fact#F1
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OK — 对照 outline-ch34:§4.5、code:§Ch1. 核心抽象
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch3. 决策清单
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F1、fact:fact#F2
- §4.8 OK — 对照 outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明、fact:fact#非主线

## Probes
- 未读懂处: §3.4.2 的「顺序反了」与 §4.4.1 首句各回读一次，已各写成一条 P3
- 回读: §3.2.1 的 23 字段表、§4.5 的落地区表与 §3.2.3.1 的偏移表各回查一次，计数与容量能对上
- 可删句: §3.7 的「五道指校验门」是唯一一处纯重复的短句
- 结构判定: Ch3 先设计、Ch4 后实现，§3.8 与 §4.9 各有小结，全篇没有读到断裂

SUBAGENT WORK END
