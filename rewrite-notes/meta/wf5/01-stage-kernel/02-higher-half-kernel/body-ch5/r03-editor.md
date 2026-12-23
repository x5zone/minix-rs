<!-- wf5 {"body_sha": "f4edfaa45763d0f426e14165bb323712382f0b10247f6c451514b3ac669073dd", "commit": "5baadffc8bd453b6a0a202a20f2eed9727804975", "dispatch": "ses_wf502highebodych503editor9724da24944a", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r03-5af16f27/artifact/body-ch5-3ae017fc.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r03-5af16f27/editor.prompt.md": 1.0}, "role": "editor", "round": "r03", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P3] §5.3 第 107 行 — 527 字符一句，`BootReport` 段套两层括注，三件事要回读才分得开。最小修法：拆成三句（寄存器捕获、`BootReport` 取值、`kern_stack_top` 派生）。依据: §5.3
- [P3] §5.4 标题与第 115 行 — 「反转核对表／反转面」偏离大纲术语「反向核对」。最小修法：统一为「反向核对表」「反向面」。依据: outline-ch5:§5.4
- [P3] §5.4 复算命令块第 147–148 行 — 两行都以 `cd os &&` 开头，整块复制时第二行会在 `os/` 下再进 `os/`。最小修法：先单独一行 `cd os`，两条 `cargo test` 不再重复；或各写成 `(cd os && …)`。依据: §5.4
- [P3] §5.4 M11 行 — 「生产 `kmain` 第一条语句即遮蔽为全局副本」与源码不符：入口先断言形参是 `.bss` 副本的高半或物理视图别名，之后才遮蔽。最小修法：改为「入口先校验形参别名，再用全局副本遮蔽形参」。依据: §5.4

## Verdicts
- §5 OK — §5, §5.0
- §5.0 OK — §5.0, outline-ch5:§构件声明
- §5.1 OK — §5.1, outline-ch5:§5.1
- §5.2 OK — §5.2, outline-ch5:§5.2
- §5.3 OK — §5.3, outline-ch5:§5.3
- §5.4 OK — §5.4, outline-ch5:§5.4
- §小结 OK — §小结, outline-ch5:§构件声明
- §术语 OK — §术语, outline-ch5:§构件声明

## Probes
- 可删句: §5.3 第 109 行括注「（`os/qemu-tests/run_qemu.sh` 的判定段）」与同句开头重复，可删。
- 术语漂移: §5.2 L9 行的「各直核面」与「自引导面」指同一组 bootface 常量；章首「宿主单测」与术语表「宿主测试」同义不同名。
- 取证腔: §5.4「现有证据」列密集列测试名，接近取证清单；作为核对表尚可接受。
- 结构判定: §5.0 的「问题入口」是标签式小节，内容其实是不变量到证据的映射表。
- 机械门: test-claim-check 23 条主张 0 失败；doc-style-lint error=0；anchor-zero-check 0 失败、3 条 WARN。

SUBAGENT WORK END
