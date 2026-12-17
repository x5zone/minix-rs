<!-- wf5 {"body_sha": "1765fee936da9ec66996cfffa8c488820d2819c8291e973ddbf560888a275660", "commit": "f2bbb140ffee21b471458d4287b8affec1a0c8c1", "dispatch": "ses_wf501bootseam01referef3d876801e86", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/artifact/seam-d5266875.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/inputs/body-ch12-7e755af2.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/inputs/body-ch34-df717afb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/inputs/body-ch5-19a2b48a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/inputs/body-ch6-015281d9.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/inputs/ch7-eded24bb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/seam/r01-aff8e7c9/reference.prompt.md": 1.0}, "role": "reference", "round": "r01", "rules": "cfea16e1578182cf", "unit": "seam", "upstream": {"body-ch12": "7e755af20201ea88a5a4767162d4cd684c2d0cb767dc2847815022d63854e154", "body-ch34": "df717afb4555b481084b0381f4fe7978542386ace941cee404098023e1d28d2d", "body-ch5": "19a2b48acdc298682433d12a0b3e863a42f7675393fcf33852fb46cc2815f6a0", "body-ch6": "015281d952974c1a1b7bf50f40aab3733c9b3be326c474d3aa25a46440a5985b", "ch7": "eded24bb22d97db47f62bec988cfd5394ea58fa54912d0af7a9ff53bf8fcef7b"}} -->
## Findings
- [P2] §3 — §3.2 把「三个接收对象」定义为内存表、内核位置记录与 `KernelInfo`，而 §1.1 用它指 `kinfo`/`kmessages`/`image[]` 三件套，同一标题概念有两套所指。 — 把 §3.2 首句限定为「Rust 侧的接收数据」并补一句与 §1.1 三件套的对应，或直接沿用 §1.1 的所指。 — 依据: §1.1, §3.2
- [P2] §6 — §6.4 说「真机门链五条，成员与判据见 §5.4 的三类门表」，但 §6.4 列的五条含 `test-kernel-image-riscv64-bootface.sh`，§5.4 的表没有它，反而以 `run_all.sh` 为门①。 — 统一两处成员：在 §5.4 的③补上 bootface 门，或把 §6.4 改为「成员见本节下表、门类划分见 §5.4」。 — 依据: §5.4, §6.4
- [P3] §6.3 — 两处括注指路（`HAS_MODS` 那条断言「见 §2.1」、`magic` 值不打印「见 §2.2 的说明」）在目标节都没有对应内容，全文只有 §6.3 提到 `HAS_MODS`。 — 在 §6.3 就地补一句解释并删去这两处括注（或经定向重做补进 §2.1/§2.2）。 — 依据: §2.1, §2.2, §6.3
- [P3] §6.1 — 「（见 §5.5 的已知诊断边界）」指向的条目在 §5.5 不存在：§5.5 只登记测试缺口四态。 — 删去括注，或改指 §6.4 第二层（QEMU `-d int` 追踪）。 — 依据: §5.5, §6.1
- [P3] §5.5 — 两处「设计 Ch4」不是本篇任何节名，实际登记 `run_self_boot` 的 halt 侧与两处 bump 池重叠臂的是 §4.3A 的失败覆盖表。 — 把「设计 Ch4」改为「§4.3A」。 — 依据: §4.3A, §5.5
- [P3] §7.5 — 符号速查缺正文反复使用的 `BOARDVARNAME`、`store_kernel_info`/`store_boot_report` 与 `pair_and_classify`，查这些符号只能全文搜索。 — 在 §7.5 补这些行，或在表头注明它们的落点节。 — 依据: §2.1, §4.4, §7.5
- [P3] §5.1 — 使用 D-I1–D-I4 时只写「与 §1.2 接收侧同名编号语义不同」，没有指回定义处 §3.2 的字段台账；§6.2 更在说明出现之前就用了 D-I2/D-I4。 — 在 §5.1 与 §6.2 首次用到时加上「（定义见 §3.2 的字段台账）」。 — 依据: §3.2, §5.1, §6.2
- [P3] §1.3 — 「全书的构造路径全集见 Ch3 §3.6」把读者送到五条 Rust 路径，而 §1.3 自己的全集是两条真实 C 路径加一条示意。 — 改为「Rust 侧的构造路径全集见 Ch3 §3.6」。 — 依据: §1.3, §3.6

## Verdicts
- §1 OK — 对照 §1.2、§2.0、§2.3：I1–I4 与代码路由一致，§1.4 掌握物与 §2.3 清单分工明确。
- §2 OK — 对照 §2.0、§2.1、§2.3：I1→§2.0、I2/I3/I4→§2.1 的路由全部兑现，§2.3 五步与 §2.1 展开序一致。
- §3 OPEN — 依据: §1.1, §3.2（§3.2 的「三个接收对象」与 §1.1 三件套冲突）。
- §4 OK — 对照 §3.7、§4.1、§4.5：门链执行序与落地区容量在两节间一致，wire 分区数字可复算。
- §5 OK — 对照 §5.1、§5.2、§5.5：四类不变量的证据与三层分工对应，十五行计数一致。
- §6 OPEN — 依据: §5.4, §6.4（五条门脚本与 §5.4 三类门表成员不一致）。
- §7 OK — 对照 §7.1、§7.4、§7.5：参见映射与构建入口齐全；§7.5 的缺项是记录级 P3。

## Probes
- 缺数字: §5.1 的证据矩阵十五行没有行号，§5.5 与 §7.5 再引用单行时只能数行或全文搜索，建议给每行一个稳定编号。
- 回读: 追 §6.4 的 GDB 断点时，`arch_boot_resume_high_half` 与 `resume_after_v1_decode` 的委托关系要先回读 §4.6 与 §6.1；§4.1 的入口表只列到 `arch_boot_resume_v1`。
- 结构判定: §1.4→§2、§2.3→§3、§3.8→§4、§4.9→§5、§5.6→§6 的章间承接都有显式指路，未发现断链。

SUBAGENT WORK END
