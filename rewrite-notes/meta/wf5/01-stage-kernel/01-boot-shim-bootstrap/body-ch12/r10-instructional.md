<!-- wf5 {"body_sha": "736d637e77e0de3c9b2e7c07e3676cdd20e9b9e9e31bde9805d9f87175e47bdf", "commit": "91fa15336acbd651d65f0df7c3dfaa28446d789a", "dispatch": "ses_wf501bootbodych110instruc7f4d7bfdb42", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r10-cc8085af/artifact/body-ch12-93c56f9c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r10-cc8085af/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r10", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
DISPATCH-ID: ses_wf501bootbodych110instruc7f4d7bfdb42（r10-cc8085af）

## Findings
- [P2] §1 — 概述称「这是 boot 进程镜像表而非调度用的进程表（§1.1）」，但 §1.1 只讲 `image[]` 是内核自带表、与 `boot_procs` 同元素类型，从未交代「调度用的进程表」是什么，回指落空，读者仍无法区分 `boot_procs` 与调度进程表。 — §1.1 的 `image[]` 段补一句「它是启动镜像表，不参与调度；调度用的进程表归进程管理篇」，或删去概述中的该对照。 — 依据: §1.1
- [P3] §1.2 — I3 段破折号后重复同一破坏形态，并自指「（§1.2 的 I3）」。 — 删去重复分句，或改为回指 §2.1/§2.3 的代码落点。
- [P3] §1.3 — riscv64 示意段的「三步」顺序自相矛盾：先 `set_machine_id`、再 `get_parameters`，最后才让 `pre_init` 整形，而前两者都由 `pre_init` 调用。 — 按调用层次重写：`pre_init` 先整形引导器串，再调 `set_machine_id` 解析板名、`get_parameters` 设键并填暂存，最后返回 `&kinfo`。

## Verdicts
- §1 OPEN — 依据: §1.1（「调度用的进程表」对照未兑现）
- §1.0 OK — outline-ch12:§1.0, fact:pre
- §1.1 RESOLVED — F-84b940537139 — "它随内核镜像常驻，不存在暂存/最终窗口"
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — outline-ch12:§1.3, fact:fact#F3
- §1.4 OK — outline-ch12:§1.4
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F2

## Probes
- 未落地前置: §2.2 的 bootstrap 段定义（低端 unpaged 引导段、引导结束后回收）落在 02 篇，本章只核对 `bootstrap_start`/`bootstrap_len` 被写入并随 I1 复制。
- 结构判定: 构件声明中 Ch1/Ch2 的「小结」两处齐全；「失败对照」未以标题或独立功能出现；§1.3 有「实现各异」「语义同一」两段明说。

SUBAGENT WORK END
