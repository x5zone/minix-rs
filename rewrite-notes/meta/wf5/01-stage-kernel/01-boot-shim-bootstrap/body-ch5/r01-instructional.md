<!-- wf5 {"body_sha": "57a833c04b3fa9480d28593e85b2992c547d404e936cb23ebde57010027028dc", "commit": "720503b15163d92cd31f36901cf59b6375424388", "dispatch": "ses_wf501bootbodych501instru0906b675ad64", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r01-7b69cf88/artifact/body-ch5-1afc961e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r01-7b69cf88/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch5": "abc999355b749c5895b4c365636b656bf503039fed385f03d3a2f8fc76e11d66"}} -->
## Findings

- [P1] §5.5 — 大纲要求缺口登记四态（含「仅静态可证」），正文只登记三态并明写「三态」，只能靠代码审阅或跨目标断言关闭的缺口被挤进「未测」或「已证明不可测」。最小修法：补「仅静态可证」行，按大纲写 run_self_boot halt 侧、两处 bump 池重叠臂与 I1 跨目标布局断言三个实例，并改掉末段「默认按未测处理」。依据: outline-ch5:§5.5
- [P2] §5.3 — 大纲指定的示范（保留区记录只有地址域非 Physical 时，经 records_cover_mixed 按页外扩仍须报 ReservedSpanWithoutSource）及其锚点 audit_source_coverage_for 未落地，正文换成了混合 authority 覆盖。最小修法：补回该示范的断言对象与失败条件（可与现例并列），并挂 [audit_source_coverage_for](os/libs/minix-boot/src/memmap_source.rs)。依据: outline-ch5:§5.3
- [P2] §5.2 — 「宿主测试」「真机门」首次出现时没有行内定义，而大纲的术语候选明确本章要靠这两个术语划清能证明什么。最小修法：首次出现处各加一句定义（开发机上运行目标代码、可用 mock 替代硬件；需要 QEMU 或硬件的门）。依据: outline-ch5:§构件声明
- [P2] §5.5 — 「§5.1 现列的十四行」与矩阵实际不符：表里有 15 个证据行（含 UEFI 发送侧例外行）。最小修法：改为「十五行」或删去计数。依据: §5.1
- [P2] §5.3 — `reserved_projection_is_also_authority_filtered` 只给名字、没有 [symbol](path) 锚点，读者无法定位；同句另一个测试是带锚点的。最小修法：补 [reserved_projection_is_also_authority_filtered](os/libs/minix-boot/src/memmap_source.rs)。依据: §5.3

## Verdicts

- §5 OK — 依据: §5
- §5.1 OK — 依据: outline-ch5:§5.1, §5.1
- §5.2 OPEN — 依据: outline-ch5:§5.2, §5.2
- §5.3 OPEN — 依据: outline-ch5:§5.3, §5.3
- §5.4 OK — 依据: outline-ch5:§5.4, §5.4
- §5.5 OPEN — 依据: outline-ch5:§5.5, §5.5
- §5.6 OK — 依据: outline-ch5:§5.6, §5.6

## Probes

- 概念依赖: 四条不变量 → 三层证据 → 缺口状态 → 门链 → 无效测试反例；§5.1 第 8 行已把与 §1.2 的同名编号拆开。
- 未落地前置: §5.3 的 `SOURCE_RECORD_STORE` 与 wire arena 在 Ch5 内没有先行定义，需自备 Ch4/D-I3 的 .bss 存储与 wire 分区背景。
- 结构判定: 节序 5.1→5.6 与大纲一致，无悬空小节；三架构对照句在 §5.4 第 65 行。
- 记忆负荷: §5.1 十五行矩阵最重；每节至多一表、同一限定不重复，可分段消化。
- 回读: §5.1 的「表后一段」与「§5.2 三类证据」是前向指路，读完全章可回收。
- 可删句: 暂无明显重复句。

SUBAGENT WORK END
