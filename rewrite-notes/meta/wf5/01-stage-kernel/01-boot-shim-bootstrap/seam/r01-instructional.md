<!-- wf5 {"body_sha": "b54c6009246e1a9c33604634e728bb96fb79433cda2e4e8205b5bad3516f2409", "commit": "f2bbb140ffee21b471458d4287b8affec1a0c8c1", "dispatch": "ses_wf501bootseam01instruf28edb020b05", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/artifact/seam-d5266875.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/inputs/body-ch12-7e755af2.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/inputs/body-ch34-df717afb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/inputs/body-ch5-19a2b48a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/inputs/body-ch6-015281d9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/inputs/ch7-eded24bb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r01", "rules": "cfea16e1578182cf", "unit": "seam", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "body-ch34": "df717afb4555b481084b0381f4fe7978542386ace941cee404098023e1d28d2d", "body-ch5": "19a2b48acdc298682433d12a0b3e863a42f7675393fcf33852fb46cc2815f6a0", "body-ch6": "015281d952974c1a1b7bf50f40aab3733c9b3be326c474d3aa25a46440a5985b", "ch7": "eded24bb22d97db47f62bec988cfd5394ea58fa54912d0af7a9ff53bf8fcef7b"}} -->
## Findings
- [P2] §3 — 「三个接收对象」在 §1.1 指 C 侧三件套（暂存 kinfo、kmessages、image[]），§3.2 却断言标题里的同一术语指三份 Rust 侧数据（两张内存表、内核位置记录、接收构造），同一术语两个所指且无过渡句。 — 在 §3.2 开头补一句两组对象的对应，或给其中一组改名。 — 依据: §1.1, §3.2
- [P2] §6 — 「真机门链五条，成员与判据见 §5.4」与 §5.4 不符：§5.4 的成员含 run_all.sh 而不含 §6.4 列出的 test-kernel-image-riscv64-bootface.sh，§6.4 后文还把 bootface 的判据推给 §5.4。 — 把 bootface 门补进 §5.4 的三类门表，或删去「成员见 §5.4」并自列本节五条。 — 依据: §5.4, §6.4
- [P3] §6.1 — 「见 §5.5 的已知诊断边界」与「值本身不打印，见 §2.2 的说明」两处回指在目标节都找不到对应内容。 — 在 §5.5/§2.2 补写说明，或改指真正展开它的位置。 — 依据: §6.1, §5.5, §2.2
- [P3] §6.1 — `prepare_kernel_image_v1` 全篇只出现这一次，§4.1/§4.2 建立的名字是 `enter_kernel_image_v1`/`prepare_and_enter_kernel_image`。 — 换成已定义的名字，或补一句两者关系。 — 依据: §4.1, §6.1
- [P3] §6.3 — 「为什么不是查 HAS_MODS 的那条，见 §2.1」在 §2.1 无对应说明，「已由窗口断言覆盖（见 §5.5 的关闭记录）」在 §5.5 也无该记录。 — 补写对应段落或改指。 — 依据: §6.3, §2.1, §5.5
- [P3] §5.5 — 两处称「设计 Ch4」，但本篇 Ch4 是「实现详解」，所引的 `run_self_boot` halt 侧与 bump 池重叠臂登记在 §4.3A。 — 改称并改指 §4.3A。 — 依据: §5.5, §4.3A
- [P3] §4.8 — 此处说 Direct Map 的建立、映射粒度与页表内容「归 02」，§7.1 却说完整机制见 07 篇 §4.4、02 篇只确认它在跳转前完成。 — 在 §4.8 补一句分工：02 管启动期建立与时机，07 篇管完整机制。 — 依据: §4.8, §7.1

## Verdicts
- §1 OK — 对照 body-ch12:§1、body-ch12:§2
- §2 OK — 对照 body-ch12:§2、body-ch34:§3
- §3 OPEN — 依据: §1.1, §3.2
- §4 OK — 对照 body-ch34:§4、body-ch5:§5
- §5 OK — 对照 body-ch5:§5、body-ch6:§6
- §6 OPEN — 依据: §5.4, §6.4
- §7 OK — 对照 ch7:§7、§7.5

## Probes
- 未落地前置: §2.1 → §3.2.2：C 接收侧 I4 的 env_get→NULL→strncmp 链在 Rust 设计里没有对应落点，§3.2.2 只说明 BOARD/board 不再生成或读取。
- 术语负荷: 「bootstrap」在 §2.2 指 C 的未分页段、在 §4.2 指 root/bump/arena 三笔分配，§4.2 只与已删字段对照，未与 §2.2 的用法对照。
- 结构判定: I1–I4 在 §1.2 与 §3.2.1 同号不同义，§3.2/§5.1/§6.3 各提示一次；限定词可维持，但没有一张对照表。

SUBAGENT WORK END
