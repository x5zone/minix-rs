<!-- wf5 {"body_sha": "cf24a688d5e68f8d983e619bd2d5362258a934872f8ad570dd0db8de939fb051", "commit": "e6b8da7636688b39758625e6eb5229c4eb6bf391", "dispatch": "ses_wf502highebodych506instrue1b0432e3c6a", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r06-28c5c94e/artifact/body-ch5-9ed63a29.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r06-28c5c94e/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r06", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.0 — J1 行的「主要证据」写成「C 侧分组静态阅读见 §2.1」，把最弱的一条证据放在主位，而 L3c/L4 的机器断言只在「测试」列，读者会以为 J1 主要靠人工阅读。 — 最小修法：改为「Rust 侧 L3c/L4 机器断言；C 侧仅静态阅读（§2.1）」。 — 依据: outline-ch5:§5.4, §5.0

## Verdicts
- §5 OK — §5, §5.0
- §5.0 OK — §5.0, §5.1
- §5.1 OK — §5.1, §5.2
- §5.2 OK — §5.2, §5.3
- §5.3 OK — §5.3, §5.4
- §5.4 OK — §5.4, §小结
- §小结 OK — §小结, §5.4
- §术语 OK — §术语, §5.4

## Probes
- 概念清单: 三层证据（宿主测试、L0–L10 布局契约、真机串口路标）→ J1–J4 四条不变量 → L0–L10（含 L3a/b/c、L6a/b/c）与 M1–M13 两套编号 → 入口面、五项判据、链尾证据、反向核对。
- 依赖图: 第 4 章启动路径 → §5.3 入口面；§2.1/§2.2A/§2.3/§2.5 → M1–M4；§3.1/§3.2/§3.5/§3.7 → M5/M6/M10/M13；§4.2/§4.4/§4.5 → M7–M9、M11。
- 引入顺序: §5.0 先给 J 名与编号去向（L 见 §5.2、M 见 §5.4），§5.1–§5.3 按证据层展开，§5.4 收反向核对；前向引用都有指路，未发现新的悬空概念。
- 工作记忆: 峰值在 §5.4（J 表加 13 行 M 表、两套覆盖状态词），§5.0 的证据地图与章末术语表承担索引；两套状态词已由作者豁免。
- 章末掌握物: 小结三条覆盖 J 状态、check-layout 与 test-higher-half 的分工、计数复算；读完能回答「哪条不变量由哪层证据守住、哪里只有边界」。
- 节序建议: 宿主 → 布局 → 真机 → 反向核对的顺序与三层证据一致，无需调整；若再排一版，只考虑把「不可证项」从长句拆成列表。
- 结构判定: 构件声明要的小结与术语都在，失败对照声明为无；「失败现场」是对 J3 证据边界的说明，不是 Ch3 式失败对照，不计违规。
- 三架构对照: §5.3 表头写「语义同一、表达式因架构而异」，捕获段写「三架构的捕获语义相同」，§5.2 L9 写「三架构同判」，已点明共同语义。
- 未落地前置: §5.3 的 BootReport<'_> 与 VirBytes/PhysBytes 来自第 4 章，本章直接取用未复述字段含义；读者需记得 Ch4 的载荷结构。

SUBAGENT WORK END
