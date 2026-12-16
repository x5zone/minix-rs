<!-- wf5 {"body_sha": "d38da66384fffd9c295b47c783316195b7ac2407c4468a1c8109d68223f3a997", "commit": "720503b15163d92cd31f36901cf59b6375424388", "dispatch": "ses_wf501bootbodych501navigaecb9c1ec4600", "reads": {"prompt/briefs/navigator.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r01-7b69cf88/artifact/body-ch5-1afc961e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch5/r01-7b69cf88/navigator.prompt.md": 1.0}, "role": "navigator", "round": "r01", "rules": "cfea16e1578182cf", "unit": "body-ch5", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "outline-ch5": "abc999355b749c5895b4c365636b656bf503039fed385f03d3a2f8fc76e11d66"}} -->
## Findings
- [P1] §5.5 — 缺口登记只列三态，与大纲 §5.5 的四态契约不符：缺「仅静态可证」，使 §5.2 刚引入的编译期断言与 §5.1 的 wire 布局守卫在登记表里无处归类。 — 补第四态「仅静态可证（关闭证据：fail-closed 分支加代码审阅，或跨目标编译期断言）」并各给一例。 — 依据: outline-ch5:§5.5
- [P3] §5.5 — 「§5.1 现列的十四行」与 §5.1 表实际的十五行不符。 — 改为「十五行」。 — 依据: §5.1
- [P3] §5.3 — `reserved_projection_is_also_authority_filtered` 与并列的负控测试不同，没有锚点。 — 补成 `[reserved_projection_is_also_authority_filtered](os/libs/minix-boot/src/memmap_source.rs)`。 — 依据: §5.3

## Verdicts
- §5 OK — §5, outline-ch5:§Ch5 大纲
- §5.1 OK — §5.1, outline-ch5:§5.1, code:§Ch2. 四条不变量
- §5.2 OK — §5.2, outline-ch5:§5.2
- §5.3 OK — §5.3, outline-ch5:§5.3
- §5.4 OK — §5.4, outline-ch5:§5.4
- §5.5 OPEN — 依据: outline-ch5:§5.5
- §5.6 OK — §5.6, outline-ch5:§5.6

## Probes
- 跳读点: §5.4 门链依赖段（① 是 ②③ 的归因基线而非执行顺序）——不跑 QEMU 时可跳过 ①②③ 逐门清单，需要判断失败归因时只读这一段。

SUBAGENT WORK END
