<!-- wf5 {"body_sha": "dfc2ac7b2b427ba6ef2cde6f96319c24e3056a6657ade5912197b04e44a8298f", "commit": "9487d7c56f3f316460bfecb76995cde33b389224", "dispatch": "ses_wf501bootbodych503editor821cd71fcc57", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r03-271ab846/artifact/body-ch5-19a2b48a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r03-271ab846/editor.prompt.md": 1.0}, "role": "editor", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch5": "abc999355b749c5895b4c365636b656bf503039fed385f03d3a2f8fc76e11d66"}} -->
## Findings
- [P3] §5.2 — 首段把三层证据说成「按执行位置划分」并断言「合起来才覆盖一条不变量的全部证据」，但编译期断言不是执行位置，且 §5.1 里 I2 只有宿主测试，读者会误以为每条不变量都有三层证据。 — 最小修法：改为「按证据产生的位置划分（宿主运行、编译期、QEMU 或硬件）」，后半句限定为「对有多层证据的不变量」。 — 依据: outline-ch5:§5.2, code:§Ch2. 四条不变量
- [P3] §5.4 — 大纲为本节指定的代码锚点 `test-memmap/src/main.rs:main` 未落地，① 行只说 run_all.sh 跑 test-memmap，读者无法从正文定位该门判据的出处。 — 最小修法：在 ① 行补 [main](os/qemu-tests/test-kernels/kernel/bootstrap/test-memmap/src/main.rs)（或点名代表性测试内核的主函数）。 — 依据: outline-ch5:§5.4, code:§Ch4. 衔接声明
- [P3] §5.1 — 两处压缩英文说法影响普通技术读者：「两个无指针扫描测试」易读成“不带指针的扫描”，「切片活过 backing」是 outlive 的直译。 — 最小修法：分别改为「两个指针残留扫描测试」与「切片在底层存储失效后仍被使用」。 — 依据: outline-ch5:§5.1, code:§Ch2. 四条不变量

## Verdicts
- §5 OK — outline-ch5:§5.1, code:§Ch2. 四条不变量
- §5.1 OK — outline-ch5:§5.1, code:§Ch2. 四条不变量
- §5.2 OK — outline-ch5:§5.2, code:§Ch2. 四条不变量
- §5.3 OK — outline-ch5:§5.3, code:§Ch2. 四条不变量
- §5.4 OK — outline-ch5:§5.4, code:§Ch4. 衔接声明
- §5.5 OK — outline-ch5:§5.5, code:§Ch4. 衔接声明
- §5.6 OK — outline-ch5:§5.6, code:§Ch2. 四条不变量

## Probes
- 可删句: §5.2 首段「证据分三层，不是“宿主 / 真机”两层」——后文表格已列出三层，这个否定式对照没有对应对象，删去不影响理解。
- 回读: §5.3 示范段一次读完吃力，第二遍对照 records_cover 与 records_cover_mixed 才分清自由区与保留区。
- 结构判定: 本章按「证据矩阵 → 三层分工 → 新增证明问题 → 门链 → 缺口四态 → 无效测试反例」推进，符合 Ch5 的证据边界主线。

SUBAGENT WORK END
