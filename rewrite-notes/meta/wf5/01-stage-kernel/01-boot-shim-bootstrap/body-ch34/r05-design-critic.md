<!-- wf5 {"body_sha": "0d1c5b89373f3ad5b6d9a41811d31328dbd27f24f97ea794ac303853b6eb4f13", "commit": "f77aad53c98733db6d640f2c7513a5597ef95ef2", "dispatch": "ses_wf501bootbodych305designd038d6ce5350", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r05-17d0174c/artifact/body-ch34-7b263105.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r05-17d0174c/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r05", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P0] §3.4（§3.4.1） — 说 `[0, 0x8020_0000)` 里有 DTB、U-Boot 镜像与 boot-shim 自身，但 DTB 暂存在 0x8c000000、boot-shim 链接在 0x84500000，U-Boot 也在 OpenSBI 之后，区间内实际是 OpenSBI 区。 — 改为只列确实在该区间内的对象，保留“OpenSBI 是唯一仍活着的读者”的结论。 — 依据: fact:pre, outline-ch34:§3.4
- [P2] §3.5（§3.5.1） — `FileBytes::Borrowed` 行说“该表在 shim 运行前写好”，但同节又说表由 `build_shim_table` 在 shim 的 `.bss` 内构建，`uboot_main` 也是运行时才装表。 — 改为“该表由 shim 在取件前写好，取件期间不再改”。 — 依据: outline-ch34:§3.5, §4.3

## Verdicts
- §3 OK — §3, outline-ch34:§本质 / 大纲原则
- §3.1 OK — §3.1, outline-ch34:§3.1
- §3.2 OK — §3.2, code:§Ch1. 核心抽象
- §3.3 OK — §3.3, code:§Ch2. 四条不变量
- §3.4 OPEN — 依据: fact:pre, outline-ch34:§3.4
- §3.5 OPEN — 依据: outline-ch34:§3.5, §4.3
- §3.6 OK — §3.6, outline-ch34:§3.6
- §3.7 OK — §3.7, code:§Ch2. 四条不变量
- §3.8 OK — §3.8, outline-ch34:§3.8
- §4 OK — §4, outline-ch34:§Ch4 大纲（实现）
- §4.1 OK — §4.1, outline-ch34:§4.1
- §4.2 OK — §4.2, outline-ch34:§4.2
- §4.3 OK — §4.3, outline-ch34:§4.3
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖
- §4.4 OK — §4.4, outline-ch34:§4.4
- §4.5 OK — §4.5, outline-ch34:§4.5
- §4.6 OK — §4.6, outline-ch34:§4.6
- §4.7 OK — §4.7, outline-ch34:§4.7
- §4.8 OK — §4.8, outline-ch34:§Ch4 大纲（实现）
- §4.9 OK — §4.9, outline-ch34:§4.9

## Probes
- 结构判定: Ch3 有章首段、失败对照与小结，Ch4 有实现顺序与小结，结构构件齐全。
- 回读: 必读九份材料已从头读到尾；正文 852 行分三段读完，无截断。
- 未核: 历史字段计数链与旧 wire 尺寸无现役代码可对，且禁读历史材料，未作判定。
- 语义歧义: §4.2.1 的 MaxAddress 末字节上界与 alloc_module_pages 的 end 复查并存，未裁决，仅记录。
- 可删句: §3.4.1 区间清单中的 DTB/U-Boot/boot-shim 三项在 0x8020_0000 以下不成立，已立 finding。

SUBAGENT WORK END
