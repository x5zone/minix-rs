<!-- wf5 {"body_sha": "7da3f21c347fc14b197f1cdb3677a90adf5988e93b5484eff0c01f0aa8a75600", "commit": "9759246d49f6220f0487d613a08053811f57ec83", "dispatch": "ses_wf501bootbodych322editor62207fd26f72", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r22-d5cb1c0e/artifact/body-ch34-df717afb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r22-d5cb1c0e/editor.prompt.md": 1.0}, "role": "editor", "round": "r22", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "6c4e8ea4b6966d420d5131c9449ff4317bd513425e93382c6a68ff809e55fcce"}} -->
## Findings
- [P3] §3.2（§3.2.3.1） — `bump` 的定义「从物理区间起点向上取页、只前进不回收的线性游标」与 §3.4 首条结论逐字重复，且此处已写「见 §3.4.2」。 — 删去定义，只留「`bump`（定义见 §3.4.2）」。 — 依据: outline-ch34:§3.2
- [P3] §3.6 章首段 — 「两条真实 C 构造路径在这里对应五条发送路径中的取件来源差异」把两条与五条写成对应关系，数量不一致，第一读不知道谁对应谁。 — 改写为「C 侧两条真实构造路径（x86-32、earm）的分歧在取参方式；Rust 侧五条发送路径的分歧在取件来源，riscv64 由示意变为真实接线」。
- [P3] §3.7 门链表后 — 「表列六项：五道校验门 + 一道准备门 `boot_validate_and_prepare`；五道指校验门」后半句语法不完整，读者数不出五道是哪五道。 — 改为「表列六项：五道校验门（`check_header`、`validate_before_tables`、`check_boot_postconditions`、`authority_has_source_record`、`validate_requiring_sources`）加一道准备门 `boot_validate_and_prepare`」。 — 依据: outline-ch34:§3.7
- [P3] §4.3A 覆盖表 — 「QEMU 可合成负例（同上脚本）」与「QEMU `neg_case`（同上脚本）」里的「同上」隔着没有脚本名的中间行，读者要回翻才能确定指哪个脚本。 — 第一次出现处写全名 `test-kernel-image-riscv64-bootface.sh`，后两处写「同该脚本」。 — 依据: outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- [P3] §4.6 — `init`/`resume` 的语义与「`resume_boot_pt_alloc` 是 `BootAlloc::resume` 的全局实例包装」在 §3.4.2、§4 章首和本节各写一次。 — 本节改为回指 §3.4.2（如「`resume_boot_pt_alloc`（§3.4.2）」），只保留本镜像续接的新信息。 — 依据: outline-ch34:§4.6

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — 对照 outline-ch34:§3.1、code:§Ch4. 衔接声明
- §3.2 OK — 对照 outline-ch34:§3.2、code:§Ch1. 核心抽象、fact:fact#F1
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch2. 四条不变量、fact:fact#F5
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch4. 衔接声明
- §3.6 OK — 对照 outline-ch34:§3.6、fact:fact#F3
- §3.7 OK — 对照 outline-ch34:§3.7、code:§Ch2. 四条不变量
- §3.8 OK — 对照 outline-ch34:§3.8、code:§Ch2. 四条不变量
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1、fact:fact#F2
- §4.2 OK — 对照 outline-ch34:§4.2、code:§Ch4. 衔接声明
- §4.3 OK — 对照 outline-ch34:§4.3、code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — 对照 outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖、code:§Ch4. 衔接声明
- §4.4 OK — 对照 outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OK — 对照 outline-ch34:§4.5、code:§Ch1. 核心抽象
- §4.6 OK — 对照 outline-ch34:§4.6、code:§Ch3. 决策清单
- §4.7 OK — 对照 outline-ch34:§4.7、fact:fact#F2
- §4.8 OK — 对照 outline-ch34:§4.8、code:§Ch4. 衔接声明
- §4.9 OK — 对照 outline-ch34:§4.9、code:§Ch4. 衔接声明

## Probes
- 可删句: §4 章首「表中列数对齐，便于按行核对」是元注释，表格本身已对齐，删去不影响理解。
- 未读懂处: §3.6 章首段的两条 C 路径与五条 Rust 路径的对应关系。
- 回读: §3.7 的「五道指校验门」需要回读上表才能数出五道。
- 结构判定: Ch3 按设计取舍展开、Ch4 按五条路径与落地区展开，两章小结分别落在 §3.8 与 §4.9，结构完整，未命中参考手册化。

SUBAGENT WORK END
