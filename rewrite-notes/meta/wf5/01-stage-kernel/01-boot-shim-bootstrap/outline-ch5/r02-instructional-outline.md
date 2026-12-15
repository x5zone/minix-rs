<!-- wf5 {"body_sha": "9627b6cc589c468156a4a68bf740cf1aea16bf3a83e43a4157e564136d36482e", "commit": "bfa7e5032dd3070bbcb4e4117ac97fa495581bfd", "dispatch": "ses_wf501bootoutline02instru508f5454a2ad", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch5/r02-ee09ddb8/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r02", "rules": "cfea16e1578182cf", "unit": "outline-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P0] §5.3 — 示范仍称「只缺 `audit_source_coverage_for` 的直接 unit 级断言」，但 `os/libs/minix-boot/src/memmap_source.rs` 的 `authority_filter_tests` 已直接调用 `audit_source_coverage_for`：`uefi_projection_cannot_be_covered_by_a_dtb_memory_record` 断言 DTB 记录覆盖时按 UEFI authority 过滤必须报错、换成 UEFI 记录才通过，`reserved_projection_is_also_authority_filtered` 覆盖保留区，失败条件「错配 authority 的记录补足覆盖后仍通过」已有单位级反例（F-60e99c3d0060 的第二点未修复）。 — 先 grep 测试名，换一个真正没有测试的缺口；或删掉这个示范，写明「validate 级与单位级均已覆盖」后再另找缺口。 — 依据: §5.3, code:§Ch2. 四条不变量
- [P2] §5.6 — 「每类给一个可观察的错误结论」没有落到任何具体实例，唯一锚点 `pairing_audit_detects_an_injected_violation` 是配对审计的负控，不是恒真测试、只调用不断言或错把宿主当真机中的任何一类，读者无从检验三类反例的判据。 — 为三类各指名一个具体测试或场景，并让锚点至少落到其中一个；若坚持用配对审计作例，就把本节改成「负控为什么必要」并删去未兑现的三类清单。 — 依据: §5.6, §本质 / 大纲原则
- 前置缺口: §5.3 的 authority 覆盖示范需先核对 `memmap_source.rs` 的单位级测试，否则会重复已有证据。

## Verdicts
- §01-boot-shim-bootstrap — Ch5 大纲 OK — §本质 / 大纲原则, §构件声明
- §本质 / 大纲原则 OK — §01-boot-shim-bootstrap — Ch5 大纲, §审查
- §构件声明 OK — §01-boot-shim-bootstrap — Ch5 大纲, §本质 / 大纲原则
- §Ch5 大纲 OK — §构件声明, §5.6
- §5.1 RESOLVED — F-d209be779474 — "UEFI 通路的例外由 `source_records_cover_the_classified_map_per_descriptor` 证明分类器直写 wire 的 per-descriptor 覆盖"
- §5.2 OK — §5.1, §5.4
- §5.3 OPEN — F-60e99c3d0060
- §5.4 OK — §5.2, §审查
- §5.5 OK — §5.2, §5.4
- §5.6 OPEN — 依据: §5.6, §本质 / 大纲原则
- §审查 OK — §Ch5 大纲, §本质 / 大纲原则

## Probes
- 未读懂处: §5.4 的「① 是 ②③ 的前提」与实际三个独立 CI job 的对应关系
- 回读: §5.1 → §5.2 → §5.4 把宿主、编译期、真机三类证据分清了
- 结构判定: 六节节序成立；§5.6 是全篇唯一没有具体例子的节

SUBAGENT WORK END
