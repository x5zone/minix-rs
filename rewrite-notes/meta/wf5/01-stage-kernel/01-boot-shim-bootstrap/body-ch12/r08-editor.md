<!-- wf5 {"body_sha": "8596118b1231985a80930729d08d3521ba3bc873cbb16f46d689c021d733f561", "commit": "9538dc61a0db0a3232c1b6e0951fc4d166b94597", "dispatch": "ses_wf501bootbodych108editore0f7f687de59", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r08-4211d44f/artifact/body-ch12-d88558eb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r08-4211d44f/editor.prompt.md": 1.0}, "role": "editor", "round": "r08", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.3 — 「谁把这三份数据准备好」承接 §1.1 的「三件套」会被读成构造侧准备 `kinfo`、`kmessages`、`image[]`，但 `image[]` 是 kernel 自带表、由 `kmain` 自己覆盖，与 I2「唯一来源是 `image[]`」冲突（同节「三份数据与参数」同） — 改为「谁把引导数据（`kinfo` 与 `kmessages` 暂存）准备好」，或点明所指三类字段 — 依据: outline-ch12:§1.3, fact:fact#F1

## Verdicts
- §1 OK — outline-ch12:§Ch1 大纲（理论）, fact:pre
- §1.0 OK — outline-ch12:§1.0, fact:pre
- §1.1 OK — outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — outline-ch12:§1.2, fact:fact#F2
- §1.3 OPEN — 依据: outline-ch12:§1.3, fact:fact#F1
- §1.4 OK — outline-ch12:§1.4, fact:fact#F2
- §2 OK — outline-ch12:§Ch2 大纲（C 实现）, fact:fact#F1
- §2.0 OK — outline-ch12:§2.0, fact:fact#F1
- §2.1 OK — outline-ch12:§2.1, fact:fact#F2
- §2.2 OK — outline-ch12:§2.2, fact:fact#F5
- §2.3 OK — outline-ch12:§2.3, fact:fact#F2

## Probes
- 可删句: §1.1 末段「三个对象的产生者与窗口差异已在上文逐项说明，这里只留一条线索」——复述上文并指路，删去不损信息
- 结构判定: Ch1 按「三对象→四不变量→三架构对照→章末自检」、Ch2 按「接收点→缺省/形状/顺序→字段映射→清单」展开，两章小结都在，ML-1/ML-2/ML-3 均有落点；构件声明中「不需要」的失败对照、问题入口、前置基础、最小复算、术语表没有以别的名字出现
- 回读: §1.1 与 §1.2 的 I1 段对「暂存 vs 最终全局」重复表述，读者要回读一次才能确认两处不是新信息

SUBAGENT WORK END
