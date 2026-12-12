<!-- wf5 {"body_sha": "9fb52b94b4c784edad6a1ee27f496503b0a57d81208ced2ab3ee00446028dc1c", "commit": "02b88482dca1390c2f94ed45eaab8a9ee37a11bc", "dispatch": "ses_wf501bootbodych121instru39c2db0b7383", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r21-4e65d876/artifact/body-ch12-b5516724.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r21-4e65d876/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r21", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.3 — “辅助面”在 §1.3、§1.4 与 §1 小结各出现一次，全章没有定义，读者会把它误当成第四类接收对象或 Ch3 的内部术语 — 删除“与辅助面”/“/辅助面”，或首次出现处改成“含 Rust 发送侧等（辅助面归 Ch3 §3.6）”并让后两处沿用 — 依据: outline-ch12:§1.3, outline-ch12:§1.4
- [P3] §1.2 — “后续调度/IPC 篇”没有篇号也没有链接，读者无法顺着指路找到对应章节 — 改为“11/12 篇（调度/IPC）”或补 11/12 篇的链接 — 依据: outline-ch12:§1.2
- [P3] §2.1 — “板名（`board_name=` 的短名）”用“短名”解释“板名”，读者仍不知道短名指什么 — 改为“板名（`board_name=` 键的值）”，或补“即 `get_board_id_by_short_name` 的短名” — 依据: outline-ch12:§2.1, fact:fact#F2
- [P3] §2.2 — “低侧 unpaged 引导段”把英文词面直接放进中文，且“低侧”不是惯用说法，读者需要回读 — 改为“低地址未分页引导段” — 依据: outline-ch12:§2.2, fact:fact#F5

## Verdicts
- §1 OK — §1, outline-ch12:§本质 / 大纲原则
- §1.0 OK — §1.0, outline-ch12:§1.0
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OPEN — 依据: outline-ch12:§1.3, outline-ch12:§1.4
- §1.4 OK — outline-ch12:§1.4, outline-ch12:§1.2
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F1

## Probes
- 未落地前置: §1.0 — 读者需自带“固件把机器交给内核”的前置图景；本章从三问直接开始，未用一页回顾补这段前史。
- 概念依赖: 交接 → 接收对象三件套 → 暂存/最终副本 → I1–I4 → 三条构造路径 → §1.4 自检 → 两次 memcpy → I4/I2/I3 → 字段表 → 代码清单；未发现逆序引入。
- 引入顺序: §1.1 的 local_cbi 在 §2.0 给签名，§1.2 的 BKL_LOCK/proc_init 与 env_get→strncmp 在 §2.1 落地，前向引用都有“见 §2.x”的桥。
- 章末掌握物: §1.4 十一行自检表与 §2.3 五步清单分工清楚，回指列完整，未发现缺行。
- 工作记忆: §1.0 第二段一次预铺 pre_init/kmain/.usermapped/kinfo/image[]/boot_procs 六个符号，负荷偏高，但 §1.1–§1.3 逐层展开，未判阻断。
- 悬空概念: “辅助面”三次未定义，已写 P2；“短名”“unpaged”各一次，已写 P3。
- 节序建议: 维持 §1.0→§1.4→§2.0→§2.3；§2.2 字段表必须在 §2.1 代码序之后，现序正确。
- 构件判定: 大纲声明 Ch1/Ch2 失败对照为无；正文无“失败对照”小节，§1.2“破坏形态”列与 §2.0/§2.1“失败形态”段属不变量定义/概念反例，未判 HARD。
- 三架构: §1.3 有“实现各异”“语义同一”两句，riscv64 全程标“示意”，未判 HARD。
- 未读懂处: §2.2“低侧 unpaged 引导段”与 §2.1“短名”两处需要回读，已分别写 P3。
- 可删句: §1.2 表后综合段与表格重复度较高，但它承担“表→§2.0/§2.1”的桥接，不建议整段删，只可压缩一句。
- 回读: §2.0 第二次 memcpy 的源地址依赖第一次复制，正文用“先有第一次复制，第二次才有正确的 kinfo.kmess”点明，回读一次即可。
- 结构判定: 理论→不变量→三路径→自检→代码→字段→清单，序合理；两处 #### 小结 符合全篇惯例。

SUBAGENT WORK END
