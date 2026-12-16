<!-- wf5 {"body_sha": "37a93fd638096bc7828e3e2874d0a38595f7dc4f06faaf1b5f8bf256b6281956", "commit": "9487d7c56f3f316460bfecb76995cde33b389224", "dispatch": "ses_wf501bootbodych503refere2a444783bd02", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r03-271ab846/artifact/body-ch5-19a2b48a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r03-271ab846/reference.prompt.md": 1.0}, "role": "reference", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch5": "abc999355b749c5895b4c365636b656bf503039fed385f03d3a2f8fc76e11d66"}} -->
## Findings
- [P2] §5.4 — 大纲指定的代码锚点 `os/qemu-tests/test-kernels/kernel/bootstrap/test-memmap/src/main.rs:main` 未落地，① 行只引门脚本，读者无法从章内核对 test-memmap 到底断言了什么。最小修法：① 行补该锚点（test-memmap 门 → 该测试内核 main）。依据: outline-ch5:§5.4
- [P3] §5.1 — 「断言」列混用断言表达式（`!ptrs.contains(&word)`、`assert_ne!`）、被测函数名（`authority_has_source_record`）、属性标记（`should_panic`）与 panic 文案片段（`source records do not cover`、`not above u32::MAX`），读者无法判断每格是表达式、宏还是期望消息。最小修法：每格统一为表达式照抄，panic 用例写 `should_panic("…")`，宏写完整调用。依据: §5.1
- [P3] §5.1 — I1 的「证据是编译期布局守卫（表后一段）」用相对位置指路，翻查时得先读完整张表才知道指哪段。最小修法：改成「见本节末『I1 的另一层证据』」这类可定位的指路。依据: §5.1
- [P3] §5.2 — 「同 §5.1 该行“不证明什么”列」用单数，而 I1 在 §5.1 是两行（发送侧地址、静态切片各一行），读者无法确定该回读哪一行。最小修法：改为「同 §5.1 的 I1 两行」。依据: §5.2
- [P3] §5.3 — 本节列的四条待补证明问题没有接入 §5.5 的四态登记（§5.5 规定每个未关闭项都要归入四态之一），读者查这四条的缺口状态时没有落点。最小修法：§5.3 末加一句「本节四条均属『未测』，登记口径见 §5.5」，或在 §5.5 补一行汇总。依据: §5.3
- [P3] §5.4 — ③ 行六个标记里四个是英文标记前缀、一个是「接收端启动」的中文转述（实际标记为 `### minix-rs kernel-image: resuming high-half boot (handoff v1 arena, riscv64)`），照单 grep 时这一项无字串可抄。最小修法：改写成该标记的可 grep 前缀，如 `resuming high-half boot`。依据: §5.4
- [P3] §5.5 — §6.3 的失败模式行写「已由窗口断言覆盖（见 §5.5 的关闭记录）」，但 §5.5 的四态表与正文都没有这条记录，读者按指针过去查不到关闭证据。最小修法：在 §5.5 补登记该缺口（状态「已关闭」，关闭证据写窗口断言），或把指针改到真正的记录处。依据: §5.5

## Verdicts
- §5 OK — 对照 outline-ch5:§Ch5 大纲、§5
- §5.1 OK — 对照 outline-ch5:§5.1、§5.1
- §5.2 OK — 对照 outline-ch5:§5.2、§5.2
- §5.3 OK — 对照 outline-ch5:§5.3、§5.3
- §5.4 OPEN — 依据: outline-ch5:§5.4
- §5.5 OK — 对照 outline-ch5:§5.5、§5.5
- §5.6 OK — 对照 outline-ch5:§5.6、§5.6

## Probes
- 缺数字: §5.4 ① 测试内核矩阵 — 只列四类内核名与三架构，没给门数/组合数（仅这四类就是 3 架构 × 4 类 = 12 次运行，run_all.sh 还跑其他内核），读者估算证据规模必须去读脚本。
- 回读: §5.1 的「表后一段」要先跳到矩阵末尾，§5.2 的「同 §5.1 该行」要回读 §5.1 的两行 I1 才能定位。
- 结构判定: 六节按「矩阵 → 证据层 → 待补证明 → 门链 → 缺口状态 → 反例」排列，按主题跳转都有落点；没有测试名索引，但十五行矩阵可线性扫。

SUBAGENT WORK END
