<!-- wf5 {"body_sha": "ed0f56291bd4d81d6e62519e267aa5deb90c792031dc0ffb55f0c9d60cdf581c", "commit": "7b1e6c9da1cf9aa2e98ebc1b1602258dbcd51486", "dispatch": "ses_wf501bootbodych313refere9596795d980f", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r13-75f91801/artifact/body-ch34-dc72a4e6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r13-75f91801/reference.prompt.md": 1.0}, "role": "reference", "round": "r13", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §3.1 — 接线状态表的三个 QEMU 门脚本只写文件名（`test-riscv64-uboot-shim.sh`、`test-kernel-image-riscv64-bootface.sh`、`test-smp-aps-aarch64.sh`），没有路径或链接，“路标清单见该脚本”无从跳转；同章 §4.3A 已给其中之一的链接 — 补上 `os/qemu-tests/` 下的 `[名](路径)` 链接
- [P2] §3.2 — 字段台账的 `module_list` 行只说“模块起点/长度是标量”，没有点名 P-9 的模块长度裁剪（大纲要求本节点名、细节见 §4.3），读者查 `BootModule.len` 口径落空 — 在该行补一句“长度按最后一段 PT_LOAD 文件尾修剪（P-9，细节见 §4.3）” — 依据: outline-ch34:§3.2
- [P3] §3.2 — “两者都未排除（`[观测]`；结论见 §5.3）”指向的 §5.3 没有讨论这两条零化候选，读者跳过去落空 — 改指真正记录结论的小节，或删掉“结论见 §5.3”只留“两者都未排除”
- [P3] §3.4 — 小节标题与正文用 `free_upper_idx`，正文却从 `freepde_start` 讲起；两者的同一关系只在 §3.4 开头一句里，冷开这一小节要先回读本节开头 — 在小节首句重复“`free_upper_idx`，即 `freepde_start` 的 wire/`KernelInfo` 侧字段名”
- [P3] §4.3 — “装载防线 A–D 的失败形态见下一段与 §3.8”，但 §3.8 只讲四类不变量反例，没有 A–D 的失败形态，指针落空 — 删去“与 §3.8”，或把 A–D 的失败形态补进 §3.8
- [P3] §4.5 — “真机 127 条 reserved”没有回指读数来源；127 的读数在 §3.2（`res=127 zeroed=127`），冷开 §4.5 的读者不知道这个数从哪来 — 在括注里加“读数见 §3.2”

缺数字: §4.6 与 §4.1 的两处“1024 页”没有互相指认（§4.1 `BOOT_PT_BUMP_PAGES` = 1024；§4.6 U-Boot shim 的“1024 页页表子区间”），读者无法判断是否同一预算。

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）、code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1、fact:fact#F4
- §3.2 OPEN — 依据: outline-ch34:§3.2（P-9 未在字段台账点名）
- §3.3 OK — outline-ch34:§3.3
- §3.4 OK — outline-ch34:§3.4
- §3.5 OK — outline-ch34:§3.5
- §3.6 OK — outline-ch34:§3.6、fact:fact#F3
- §3.7 OK — outline-ch34:§3.7
- §3.8 OK — outline-ch34:§3.8
- §4 OK — outline-ch34:§Ch4 大纲（实现）
- §4.1 OK — outline-ch34:§4.1
- §4.2 OK — outline-ch34:§4.2、fact:fact#F1
- §4.3 OK — outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A
- §4.4 OK — outline-ch34:§4.4、code:§Ch1. 核心抽象
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7、fact:fact#F1
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 回读: §3.8 使用 D-I1–D-I4 时不重复定义，只靠章首一句“定义见 §3.2”；冷开 §3.8 必须回读 §3.2 的字段台账
- 结构判定: §3.7 的门序是两段长句而不是逐门顺序表；查“某道门在哪条路径跑”只能在句子里扫，§4.4 又只给门类不给顺序
- 速查缺口: 本章没有“符号 → 小节”索引，`BootStorage`/`KernelInfo`/`BootReport` 等高频符号的落点只能通读或 grep

SUBAGENT WORK END
