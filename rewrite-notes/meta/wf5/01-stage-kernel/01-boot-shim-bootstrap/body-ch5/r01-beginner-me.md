<!-- wf5 {"body_sha": "b6e0593e6595f3e3075f150717368cc006cdda0daaf56617757dad7ec6be7705", "commit": "720503b15163d92cd31f36901cf59b6375424388", "dispatch": "ses_wf501bootbodych501beginnf6766b90cfe3", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r01-7b69cf88/artifact/body-ch5-1afc961e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r01-7b69cf88/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch5": "abc999355b749c5895b4c365636b656bf503039fed385f03d3a2f8fc76e11d66"}} -->
## Findings
- [P0] §5.5 — 正文称“§5.1 现列的十四行”，但 §5.1 证据矩阵实为 15 行 — 把“十四行”改成“十五行”并核对“全部是宿主或 pin 证据”仍成立 — 依据: §5.1
- [P1] §5.3 — 本节示范与缺口条目未兑现 Ch5 大纲：大纲要求以保留区非物理域守卫（`audit_source_coverage_for` / `records_cover_mixed` / `ReservedSpanWithoutSource`）作示范、I3 问单次填充，正文改成混合 authority 覆盖示范并把 I3 换成 UEFI 发送侧例外，且未落 `audit_source_coverage_for` 锚点 — 按 outline-ch5 §5.3 恢复保留区非物理域示范与 I1–I4 对应缺口，补齐锚点 — 依据: outline-ch5:§5.3
- [P1] §5.5 — 缺口只登记“三态”，遗漏大纲明确要求的第四态“仅静态可证”（如 `run_self_boot` halt 臂与两处 bump 池重叠靠代码审阅、I1 wire 布局靠跨目标编译断言） — 把表扩为四态并补“仅静态可证”一行及实例 — 依据: outline-ch5:§5.5
- [P2] §5.2 — “宿主测试”“真机门”首次出现未行内定义，读者易把“真机门”误解为真实硬件 — 在 §5.2 首段补一句行内定义（宿主测试=开发机上运行目标代码、可 mock 硬件的测试；真机门=需 QEMU 或真实硬件的端到端门） — 依据: outline-ch5:§5.2
- [P3] §5.1 — 同一概念先后写成“编译期布局守卫”“编译期布局断言”“编译期跨目标断言” — 统一为一个名称并在首次出现处定义 — 依据: §5.1
- [P3] §5.6 — 大纲要求与 §5.2 边界表回指，正文第 3 反例只指向 §5.4 的真机门 — 补一句回指 §5.2 的三类证据边界表 — 依据: outline-ch5:§5.6

## Verdicts
- §5 OK — 依据: outline-ch5:§本质 / 大纲原则, outline-ch5:§Ch5 大纲
- §5.1 OK — 依据: outline-ch5:§5.1, code:§Ch2. 四条不变量
- §5.2 OPEN — 依据: outline-ch5:§5.2
- §5.3 OPEN — 依据: outline-ch5:§5.3
- §5.4 OK — 依据: outline-ch5:§5.4, code:§Ch4. 衔接声明
- §5.5 OPEN — 依据: outline-ch5:§5.5
- §5.6 OK — 依据: outline-ch5:§5.6

## Probes
- 未读懂处: §5.3 第 55 行“本 authority 记录存在（`.any()` 通过），但本 authority 的子集不覆盖 map”的混合 authority 分层路径，需回看 Ch3/Ch4 才能完全跟上
- 结构判定: 章首段为证据边界散文，无失败对照，有小结，符合 Ch5 结构判据
- 可删句: 暂未发现可删且不损证据边界的句子

SUBAGENT WORK END
