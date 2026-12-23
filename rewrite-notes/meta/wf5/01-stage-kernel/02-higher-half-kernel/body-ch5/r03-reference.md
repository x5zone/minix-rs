<!-- wf5 {"body_sha": "dfedfc80c01c829bb55030706752895ae8808762554489a6f97778a39ce7b90b", "commit": "5baadffc8bd453b6a0a202a20f2eed9727804975", "dispatch": "ses_wf502highebodych503refere5dcfd79ab964", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r03-5af16f27/artifact/body-ch5-3ae017fc.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r03-5af16f27/reference.prompt.md": 1.0}, "role": "reference", "round": "r03", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P2] §5.0 — J2 行的机制「细表与粗档」全章只此一处、没有定义，主要证据「边界异常由测试覆盖」是同义反复，按表速查查不到具体对象。 — 换正式名并加术语条目；主要证据列写 L5/L7/L9、M10/M12 或「见测试列」。 — 依据: §5.0
- [P2] §5.4 — M1–M13 表没有指回 J1–J4，也没说明 J 映射在 §5.0；J3 无对应机制行，大纲要求的 J1–J4 对照在此查不到。 — 表前加「J1–J4 入口映射见 §5.0」，并补「对应不变量」列或行末注 J 号。 — 依据: §5.4, §5.0
- [P2] §5.3 — 只讲 run_qemu.sh 的判定方式，没给可复制的单测命令；文末命令块只有 run_all.sh，想只跑 test-higher-half 时无处可查（脚本用法 `<arch> <test_efi_path>`）。 — 补一行 `os/qemu-tests/run_qemu.sh x86_64 <test_efi_path>` 并指向 `os/qemu-tests/README.md` 取路径。 — 依据: §5.3
- [P3] §5.2 — L3 行「首段 PT_LOAD 的计数与 VMA/LMA = 该架构预期基址」把计数与地址等式并置，读者会读成「计数等于基址」。 — 改成「段数 ≥ 1；首段 VMA/LMA = 预期基址（子断言见下）」。 — 依据: §5.2
- [P3] §5.4 — 失败现场与复算命令挂在 M 表之后，只有加粗引语、没有标题，目录里查不到，小结也无法指路。 — 提升为带编号的小节（如 `### 5.5 失败现场与复算命令`），或在 §5.0 导读加一行指路。 — 依据: §5.4
- [P3] §术语 — 术语表只有 5 条，全章反复使用的 J1–J4、M1–M13 两套编号没有条目，L3a/b/c 与 L6a/b/c 也没有。 — 至少补 J1–J4 与 M1–M13 两行（各一句话），子断言可并入 L0–L10 条。 — 依据: §术语

## Verdicts
- §5 OK — §5. 测试, outline-ch5:§Ch5 大纲（测试）
- §5.0 OPEN — 依据: §5.0
- §5.1 OK — §5.1, outline-ch5:§5.1
- §5.2 OK — §5.2, outline-ch5:§5.2
- §5.3 OPEN — 依据: §5.3
- §5.4 OPEN — 依据: §5.4, §5.0
- §小结 OK — §5, §小结
- §术语 OK — §5, §术语

## Probes
- 缺数字: §5.1 第二张表只列 24 个代表项，47 个 loader 测试里其余 23 个没有名单；查具体测试只能自己跑 grep。
- 缺数字: §5.2 L9 行只写「= KERN_SIZE」，数值 0x40_0000 要到 §5.4 不可证项段才出现。

SUBAGENT WORK END
