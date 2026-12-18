<!-- wf5 {"body_sha": "19a904ecc0038cfd2edaba6d386e87230c05efcdc5933adc9c3435573a73075d", "commit": "b9a4b067771be7159f8383d01e9374f965f69882", "dispatch": "ses_wf502highebodych119beginne7e38f822e06", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r19-51243973/artifact/body-ch12-32d86e6e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch12/r19-51243973/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r19", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch12": "5c616150e7538acfd4ba414295667a67b7039a0ef4a0e1f222aef21dd35472c9"}} -->
## Findings
- [P2] §2.2 — 掩码推导自相矛盾：`0xF0000000` 低 28 位为 0 只能推出 `p_vaddr` 与 `p_paddr` 的低 28 位相同，推不出「`p_vaddr` 低 27 位为 0」；若真为 0，掩码结果是 0 而不是 `p_paddr`，且 `READ` 对全部 `PT_LOAD` 都套 `LOADADDR`，「`.unpaged_*` 段不经 `LOADADDR` 对账」应写成「掩码对它们是恒等」。最小修法：括注改为「故 `p_vaddr` 与 `p_paddr` 的低 28 位相同」，末句改为「`.unpaged_*` 段掩码后仍是自身」。依据: fact:fact#F4, outline-ch12:§2.2
- [P3] §2.1 — 链接脚本节选的说明注释以 `/*` 开头却没有结束的 `*/`，读者会以为节选被截断。最小修法：该行末尾补 `*/`。依据: fact:fact#F1

## Verdicts
- §1 OK — §1.0, outline-ch12:§Ch1 大纲（理论）, fact:pre
- §1.0 OK — §1.1, §1.2, outline-ch12:§1.0
- §1.1 OK — §1.0, §1.2, outline-ch12:§1.1, fact:fact#F1
- §1.2 OK — §1.1, §2.1, §2.5, outline-ch12:§1.0
- §1.3 OK — §1.1, outline-ch12:§1.0, fact:pre
- §1.4 OK — §1.1, §1.2, outline-ch12:§1.2
- §2 OK — §1.4, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.0 OK — §2. C 源码分析, outline-ch12:§Ch2 大纲（C 源码分析）
- §2.1 OK — §1.1, outline-ch12:§2.1, fact:fact#F1
- §2.2 OPEN — 依据: fact:fact#F4, outline-ch12:§2.2
- §2.2A 两段式布局：unpaged 段与高半段 OK — §2.1, §2.5, fact:fact#F1
- §2.3 OK — §1.2, §2.5, outline-ch12:§2.4, fact:fact#F2
- §2.4 OK — §1.2, §2.2A, outline-ch12:§2.3, fact:fact#F3
- §2.5 OK — §2.3, §2.4, outline-ch12:§2.3, fact:fact#F3
- §2.7 OK — §2.3, §2.5, outline-ch12:§2.7
- §2.8 OK — §2.1, §2.2, §2.3, §2.4, §2.5, §2.7, outline-ch12:§2.8

## Probes
- 未读懂处: §2.4 第 370 行「反排到 add_memmap 之前」的「反排」；上下文能猜出是把次序颠倒，词语本身不常见
- 可删句: §2.3 第 2 条关于哨兵槽与帧指针链的括注可压成一句，不影响 J4 的结论
- 回读: §2.1 的三种 `AT()` 写法表与 §2.2 的掩码推导各回读一次才理清
- 结构判定: Ch1 用四时刻与 J1–J4 立总纲，Ch2 按链接→装载→入口→映射展开并回收到 C 源，主线连贯，没有需要跳过的节

SUBAGENT WORK END
