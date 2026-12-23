<!-- wf5 {"body_sha": "d279d026dfc2420cee17558ed3ec0bc0d6eb025157c6c0e0d0a336b23b235f2d", "commit": "5baadffc8bd453b6a0a202a20f2eed9727804975", "dispatch": "ses_wf502highebodych503instru4e4480e6345d", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r03-5af16f27/artifact/body-ch5-3ae017fc.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch5/r03-5af16f27/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r03", "rules": "96a31eba71f10e3f", "unit": "body-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "outline-ch5": "82011024ab9b78d8d1e7b6b61b4f0923f028c93d1ae6388a9dc20363b13d423a"}} -->
## Findings
- [P1] §5.3 — 捕获方式一段并列三架构 asm 序列，没有一句点明三者同义：都是抓 FP、PC、SP 交给 kmain_verify，寄存器只是各架构的传参方式；也没标注每条指令抓哪个值，读者只能自己反推。最小修法：先写共同语义，再把三条序列按「FP: …；PC: …；SP: …」列出。依据: outline-ch5:§5.3
- [P2] §5.3 — sp_exact 的 x86_64 表达式 sp + 24 == kern_stack_top 没有解释 24 的来历；§5.4 M13 虽列了 and rsp,-16 + push 0 + sub rsp,8，却没有把它与 24 对上，读者无法判断这是栈形推导还是笔误。最小修法：在表后补一句把 24 拆开（call 压返回地址 8 字节，push 0 与 sub rsp,8 共 16 字节），或指回 §4.4 已讲过的栈形。依据: code:§Ch2. 四条不变量, outline-ch5:§5.3
- [P2] §5.4 — 反转核对表只有 M1–M13 行，没有大纲要求的 J1–J4 对照；§5.0 的 J 表给了小节与部分测试，但没有每条不变量的覆盖状态，读者要自己把两张表拼成「J → 证据层 → 可证/部分可证」。最小修法：在 M 表前加四行 J1–J4 → M 行 → 覆盖状态，或给 M 表加一列 J 编号。依据: outline-ch5:§5.4
- [P3] §5.4 — M2 的现有证据写「kernel.lds 的三个 unpaged_*.o 输出段」，与 §5.2 L10 行的「.unpaged_text/.unpaged_data/.unpaged_bss 三个收段」对不上：unpaged_*.o 是输入对象，不是输出段。最小修法：改成「三个 .unpaged_* 输出段（收 unpaged_*.o）」。依据: §5.2
- [P3] §5.3 — kmain_verify 的链接写成 [fn kmain_verify](os/kernel/src/lib.rs:fn kmain_verify)：可见文本带 fn 前缀，链接目标仍是 path:symbol。最小修法：改为 [kmain_verify](os/kernel/src/lib.rs)。依据: §5.3
- [P3] §5 — 章首段写「宿主单测」，正文与术语统一用「宿主测试」，同一层证据两个名字。最小修法：章首段改为「宿主测试」。依据: §5.1

## Verdicts
- §5 OK — outline-ch5:§本质 / 大纲原则
- §5.0 OK — outline-ch5:§Ch5 大纲（测试）
- §5.1 OK — outline-ch5:§5.1
- §5.2 OK — outline-ch5:§5.2, code:§Ch4. 衔接声明
- §5.3 OPEN — 依据: outline-ch5:§5.3, code:§Ch2. 四条不变量
- §5.4 OPEN — 依据: outline-ch5:§5.4
- §小结 OK — §5.1, §5.2, §5.3, §5.4
- §术语 OK — §5.2, §5.3, §5.4

## Probes
- 未落地前置: §5.1 的 32 位 PageSize::None 臂宿主不可达（大纲 §5.1 边界第三项）在本节没有落点，正文只在 §5.4 的不可证项出现；从 §5.1 进入的读者需要一句指路。
- 结构判定: 节序 5.1→5.2→5.3→5.4 合理：先列现有测试视角，再给反转核对；§5.0 的 J→小节表足以当前置地图。

SUBAGENT WORK END
