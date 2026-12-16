<!-- wf5 {"body_sha": "265da991a531f15ea26c2aa92c9dd92177ab4189f82b89bbe229278975c5e574", "commit": "720503b15163d92cd31f36901cf59b6375424388", "dispatch": "ses_wf501bootbodych501referef3e76dc16779", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r01-7b69cf88/artifact/body-ch5-1afc961e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r01-7b69cf88/reference.prompt.md": 1.0}, "role": "reference", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch5": "abc999355b749c5895b4c365636b656bf503039fed385f03d3a2f8fc76e11d66"}} -->
## Findings
- [P1] §5.5 — 缺口表只登记三态，删去了大纲要求的第四态「仅静态可证」及其关闭证据，正文还写明“缺口只登记三态”。 — 补回「仅静态可证」一行，并登记大纲给的两例：run_self_boot halt 侧与 bump 池重叠的两条 halt 臂靠代码审阅，I1 的 wire 布局靠跨目标编译断言。 — 依据: outline-ch5:§5.5, code:§Ch4. 衔接声明
- [P2] §5.5 — “§5.1 现列的十四行”与实际十五行不符。 — 改为“十五行”。 — 依据: §5.1, outline-ch5:§5.5
- [P2] §5.3 — 示范换成了混合 authority 覆盖，大纲指定的“保留区记录改为非物理域仍须报 ReservedSpanWithoutSource”用例及其断言对象、失败条件都没有出现。 — 补回该示范，或保留现示范并加一条该用例。 — 依据: outline-ch5:§5.3
- [P3] §5.2 — 同一分层在标题与正文里混用“三类证据”与“三层证据”。 — 统一为“三层证据”，并同步 §5.4 的回指。 — 依据: §5.2

## Verdicts
- §5 OK — 对照 §5, outline-ch5:§Ch5 大纲
- §5.1 OK — 对照 §5.1, outline-ch5:§5.1
- §5.2 OK — 对照 §5.2, outline-ch5:§5.2
- §5.3 OPEN — 依据: outline-ch5:§5.3
- §5.4 OK — 对照 §5.4, outline-ch5:§5.4
- §5.5 OPEN — 依据: outline-ch5:§5.5, code:§Ch4. 衔接声明
- §5.6 OK — 对照 §5.6, outline-ch5:§5.6

## Probes
- 缺数字: §5.1 表没有“证据层”列，读者要回 §5.2 才能判断每行是宿主测试、pin 还是真机门。
- 回读: §5.1 用 §1.2 的接收侧 I1–I4 区分同名编号，但 §1.2 不在本章切片，必须回前一单元。
- 结构判定: §5.6 的三类反例与 §5.2 的三层证据没有显式对应，读者要自己配对。

SUBAGENT WORK END
