<!-- wf5 {"body_sha": "f5270e6ef58194200e44a87f544f768bd910036bfc3b9a978e1555a814acfeb0", "commit": "af0ba328d69a3a847e491b07c2f65fe956f80ce3", "dispatch": "ses_wf502higheoutline02editor31402b82ec1e", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch6.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch6/r02-b707ef33/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "outline-ch6", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P3] §6.2 — 两处示例值缺出处：第二组的 `0xF0400000`/`0x00400000` 来自 C 的 `kernel.lds`（`_kern_vir_base`/`_kern_phys_base`），第五组的 `0xffffffc000200144` 依赖测试载体把 `kern_phys_base` 设为 DRAM 基址 `0x80000000` 而不是链接地址 `0x80200000`；读者会把这两个常量当成 Rust `.ld` 的值，或按 `0x80200000` 算 `delta` 得到另一个 PC。 — 最小修法：在常量计算前注明 C 文件与两个符号，并在第五组补「测试载体 `kern_phys_base = 0x80000000`」或直接给出 `delta` 的值。 — 依据: §6.2

## Verdicts
- §02-higher-half-kernel — Ch6 大纲 OK — §02-higher-half-kernel — Ch6 大纲, §本质 / 大纲原则
- §本质 / 大纲原则 OK — §本质 / 大纲原则, §02-higher-half-kernel — Ch6 大纲
- §构件声明 OK — §构件声明, §02-higher-half-kernel — Ch6 大纲
- §Ch6 大纲（诊断） OK — §Ch6 大纲（诊断）, §本质 / 大纲原则
- §6.1 RESOLVED — F-160b6094020a — "三个时刻分别以故障地址、出现时机与日志位置区分"
- §6.2 RESOLVED — F-16a19a9a0966 — "`grep -c ': AT(' os/kernel-image/*.ld` 得各 4 条"
- §6.2 RESOLVED — F-6b0926c667d9 — "x86_64/aarch64 另有 `PC outside the loaded kernel image`"
- §6.2 RESOLVED — F-b015caf4a938 — "生产镜像的 `nm` 值本身就是高半 VMA，不另加 `delta`"

## Probes
- 结构冗余: §6.2 第一组的手工 `readelf` 读数与第三组的 `check-layout.sh` 覆盖同一批布局判据（L1/L3/L4/L5/L6）；保留双层是因为一组给单段读数、一组给断言与退出码，判可接受。
- 最强结构风险: §6.2 第五组把 GDB 连接、三架构寄存器名与 riscv64 `delta` 换算压在同一组，工作记忆负荷最高；仍成立是因为它是「跳转与切栈是否同时生效」的唯一终局观测，且命令与预期读数成对给出，可按段执行。
- 三架构: §本质 第二行写明「三层排查顺序语义同一、具体读数因架构而异」，没有只并列三种机制。
- 回读: §6.1 的 ①–⑦ 在单句里展开，第一遍需要回读；它按「症状 → 怀疑 → 确认动作」成列，查表读法可接受。

SUBAGENT WORK END
