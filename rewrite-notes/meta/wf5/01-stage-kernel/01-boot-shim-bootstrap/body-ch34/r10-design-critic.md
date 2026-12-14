<!-- wf5 {"body_sha": "1c1202de8a656422b11b2f5490f288bf465ad91c1eb33965e11568726c4adb02", "commit": "86d670fa57fee81774e3cf79b60b8a6b70ef4f20", "dispatch": "ses_wf501bootbodych310design96033f865eab", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r10-4e9b2afa/artifact/body-ch34-f92a44eb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r10-4e9b2afa/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r10", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P2] §3.2 — 台账导语称「19 行、22 个字段」，但表实为 20 个数据行，按三个合并行各计两个字段共 23 个字段（`user_sp` 行也在表内），与 C `kinfo_t` 的退场字段数差一。 — 把导语改成「20 行、23 个字段」，或删去 `user_sp` 行并注明它只在交接结构里删除、仍活在 `KinfoStruct`。 — 依据: outline-ch34:§3.2, fact:fact#F1
- [P2] §3.2 — 「这十二处都落在 GET_MONPARAMS 的 wire 上可观察」对 `cttyline`/`cttybaud` 不成立：C 的 `mb_set_param` 设置专用字段后仍把记录写进 `param_buf`，Rust 也把它们当普通记录保留，GET_MONPARAMS 的字节相同。 — 改成「前十处与前导空白在 GET_MONPARAMS 的 wire 上可观察；`cttyline`/`cttybaud` 的差异在 C 的专用字段（随 GET_KINFO 整结构可见）与 Rust 的 early_console 配置之间」。 — 依据: outline-ch34:§3.2
- [P2] §3.3 — 「内核镜像、模块、bump 池、arena 分别由 VM 交接或 DM 覆盖扣除」把 arena 说成被永久扣除，与 §4.6 的 arena 生命周期合同（解码后即可回收）及 `vm_handoff` 的 `decoded_map_survives_arena_poison_and_reissues_the_arena_frames` 相抵。 — 改成「内核镜像、模块、bump 池由 VM 交接扣除；arena 在 UEFI 路径随保留区不进入空闲表，U-Boot shim 路径按 §4.6 的生命周期合同可回收」。 — 依据: outline-ch34:§3.3, §4.6
- [P2] §3.6 — 「两个直核面在 run_self_boot 内用同一份 DTB 解析与同一份 audit_source_coverage」不实：`run_self_boot` 只调 `report.validate_requiring_sources(RamAuthority::DTB)`，严格分支用的是 `audit_source_coverage_for`，`kernel-image` 里没有 `audit_source_coverage` 调用。 — 改成「用同一份 DTB 解析，并在发布前经 `validate_requiring_sources` 跑同一套来源审计」。 — 依据: §3.6, §3.3

## Verdicts
- §3 OK — outline-ch34:§本质 / 大纲原则, code:§Ch1. 核心抽象
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OPEN — 依据: outline-ch34:§3.2, code:§Ch1. 核心抽象
- §3.3 OPEN — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OPEN — 依据: outline-ch34:§3.6, code:§Ch3. 决策清单
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1
- §4.2 OK — outline-ch34:§4.2
- §4.3 OK — outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — outline-ch34:§4.4
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 未读懂处: 无；九个必读文件已全部读完。
- 对照核验: 文档内六个 [ARCH] 标签与设计 P-6/P-7/P-8/P-9、D-I2 及对应代码注释逐一对应。
- 三架构核验: §3.4.3 的 TTBR1、PML4 256–511、Sv39 L2 256–511 与三份 paging 实现一致。

SUBAGENT WORK END
