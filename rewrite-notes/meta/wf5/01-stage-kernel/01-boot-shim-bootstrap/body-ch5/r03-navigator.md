<!-- wf5 {"body_sha": "e754517109fa3c2fb0dcfda254b891eb1faa2e73f74e89f9a962aff7ec594516", "commit": "9487d7c56f3f316460bfecb76995cde33b389224", "dispatch": "ses_wf501bootbodych503naviga73b235faabbb", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r03-271ab846/artifact/body-ch5-19a2b48a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r03-271ab846/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch5": "abc999355b749c5895b4c365636b656bf503039fed385f03d3a2f8fc76e11d66"}} -->
## Findings
- [P3] §5.1 — I3 条目的证据摘要只列前缀测试与五个单次填充测试，矩阵里却还有「I3 UEFI 发送侧例外」一行，读者按条目对表会漏掉这一族。 — 条目末补一句「UEFI 发送侧另有 per-descriptor 覆盖测试（表中例外行）」。 — 依据: §5.1, code:§Ch2. 四条不变量
- [P3] §5.2 — 「同 §5.1 该行“不证明什么”列」用单数指 I1，而 §5.1 的 I1 有两行，读者无法确定回指哪一行。 — 改为「同 §5.1 两个 I1 行」。 — 依据: §5.1, §5.2
- [P3] §5.4 — riscv 六个标记中英文混排（四个英文、一个中文、一个中英混排），读者无法判断哪些是脚本的字面输出。 — 统一抄脚本字面标记，中文解释放进括注。 — 依据: §5.4, outline-ch5:§5.4

## Verdicts
- §5 OK — §5, outline-ch5:§Ch5 大纲
- §5.1 OK — §5.1, code:§Ch2. 四条不变量
- §5.2 OK — §5.2, code:§Ch2. 四条不变量
- §5.3 OK — §5.3, code:§Ch3. 决策清单
- §5.4 OK — §5.4, outline-ch5:§5.4
- §5.5 OK — §5.5, code:§Ch4. 衔接声明
- §5.6 OK — §5.6, outline-ch5:§5.6

## Probes
- 跳读点: §5.4 的「门链依赖是归因关系」段（第 73 行）可单独跳读：它说明缺 ①/②/③ 任一类门时证据链断在哪一环、不能归因于谁，不依赖 §5.1 的矩阵。
- 可删句: §5.2 首句的「不是“宿主 / 真机”两层」在纠正一个本章此前没有出现过的二分法；删掉这个否定式框架，「证据分三层」照样成立。
- 回读: §5.3 的示范段要对着 §5.1 的表来回读：先确认 authority 过滤已有覆盖，再分清保留区非物理域是新断言对象，一遍读下来容易混成“都还没测”。
- 结构判定: 节序 5.1 矩阵 → 5.2 分层 → 5.3 待补 → 5.4 真机门 → 5.5 缺口 → 5.6 反例可跳读；只有「真机门」的定义（§5.2）与展开（§5.4）被 §5.3 隔开，跳读者需回看 §5.2。

SUBAGENT WORK END
