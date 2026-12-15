<!-- wf5 {"body_sha": "0159c1084df9273ac758bfe6690207c6eebe017d89e094d27d231b52c0e0ba48", "commit": "9759246d49f6220f0487d613a08053811f57ec83", "dispatch": "ses_wf501bootbodych322referebe5c6e78061d", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r22-d5cb1c0e/artifact/body-ch34-df717afb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r22-d5cb1c0e/reference.prompt.md": 1.0}, "role": "reference", "round": "r22", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "6c4e8ea4b6966d420d5131c9449ff4317bd513425e93382c6a68ff809e55fcce"}} -->
## Findings
- [P3] §3.2 类型分工表与「四个类型不合并」段 — 四个类型名都没有源码锚点，`authority_has_source_record` 首次出现也无解释或指路，速查只能靠后文搜索 — 给 `BootReport`/`BootHandoffV1`/`BootStorage`/`KernelInfo` 各加 [symbol](path) 链接，并在 `authority_has_source_record` 首次出现处补「（见 §3.7）」 — 依据: outline-ch34:§3.2, code:§Ch1. 核心抽象
- [P3] §3.2 wire 字节布局段首 — `envelope_offsets` 首次出现是纯文本，偏移表无法跳到派生代码，锚点要到 §4.6 才出现 — 首次出现处写成 [envelope_offsets](os/libs/minix-boot/src/handoff_v1.rs) — 依据: outline-ch34:§3.2, code:§Ch4. 衔接声明
- [P3] §3.5「条件编译的落点收敛」条 — `qemu-test-kernels` 的 10 处 gate 只写「在 `uefi_helpers.rs`」没有链接，同段的 7 处 feature 属性却给了 [lib.rs] — 给 `uefi_helpers.rs` 补一个链接 — 依据: outline-ch34:§3.5
- [P3] §4.2 描述符分类末段 — `BOOT_IDENTITY_MAP_END` 的定义位置写成纯路径文本 `os/arch/src/lib.rs`，不是可跳转锚点 — 改为 [BOOT_IDENTITY_MAP_END](os/arch/src/lib.rs) — 依据: outline-ch34:§4.2

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OK — outline-ch34:§3.2, fact:fact#F1
- §3.3 OK — outline-ch34:§3.3, fact:fact#F5
- §3.4 OK — outline-ch34:§3.4, fact:fact#F5
- §3.5 OK — outline-ch34:§3.5
- §3.6 OK — outline-ch34:§3.6, fact:fact#F3
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2
- §4.3 OK — outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6, code:§Ch4. 衔接声明
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 缺数字: §3.2 分区容量表与 §4.2 容量上限段 — `WIRE_MEMMAP_CAP`/`WIRE_RESERVED_CAP` 全篇没有数值，容量列只有数字没有常量名，速查要两节对读。
- 回读: §3.1.1 接线状态表自称权威，§3.6 与 §4 章首的路径表不再复述状态；查某条路径是否接线必须回到 §3.1.1。
- 结构判定: §4 章首给了阅读顺序路由，§3 章首没有；§3 靠 §3.2 的五行主线与 §3.7 的门表定位，速查可用但没有统一入口。

SUBAGENT WORK END
