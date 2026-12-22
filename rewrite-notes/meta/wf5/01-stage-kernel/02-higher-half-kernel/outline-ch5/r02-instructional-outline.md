<!-- wf5 {"body_sha": "8048286fd3a8980200e0e0d2c8e7394014918d134765f075a124397c981a0c7f", "commit": "075422d64fd72a8edb8ecc610770f9233ed8f109", "dispatch": "ses_wf502higheoutline02instru1d9d40e9cf5a", "reads": {"prompt/briefs/instructional-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r02-5b2ce903/instructional-outline.prompt.md": 1.0}, "role": "instructional-outline", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P2] §5.3 — 边界句说 x86_64/aarch64 的 PC「不进 PASS 判定只打印 INFO」，与同节锚点 kmain_verify 的实现不符：非 riscv64 的 pc_ok = pc_in_image 参与 PASS 判定，且代码没有任何 INFO 输出；低地址进入只说明不要求高半，不说明不判 PC。 — 最小修法：改为「x86_64/aarch64 的 PC 只查是否落在已装载镜像内、不要求高半（低地址进入是预期值）；riscv64 才要求 PC 在高半」。 — 依据: code:§Ch2. 四条不变量, §5.3

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 RESOLVED — F-9a8068f38f34 — "本章大纲按三层证据组织：宿主单测、布局断言 L0–L10、真机门链；每条不变量落到可执行证据并标出边界。"
- §本质 / 大纲原则 RESOLVED — F-41f4742cc7cf — "L9 布局断言与三份测试内核三架构同判，L10 仅 x86_64"
- §构件声明 RESOLVED — F-bb7eb4e2a82c — "宿主单测：证明解析、装载仿真与建表在无硬件环境下的语义"
- §Ch5 大纲（测试） OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §5.1 RESOLVED — F-cfa5174f8e4d — "`test_bss_region_is_zeroed_after_load` 逐字节核对 `[0, filesz)` 保留文件字节、`[filesz, memsz)` 清零"
- §5.2 RESOLVED — F-26103908e6d9 — "os/kernel-image/src/gates.rs:bootface_layout_constants_are_pinned"
- §5.2 RESOLVED — F-b51504c8783d — "L5 跨距 2 MiB 对齐、L7 引导栈符号落末段、L9 跨距等于共享 `KERN_SIZE`"
- §5.3 RESOLVED — F-2af08d130803 — "入口面指 `kmain` 入口处由裸函数抓取 SP、PC、FP 三个寄存器并交给 `kmain_verify` 的验证点"
- §5.3 RESOLVED — F-53b613de7e1a — "os/qemu-tests/test-kernels/kernel/bootstrap/test-higher-half/src/main.rs:main"
- §5.3 OPEN — 依据: code:§Ch2. 四条不变量, §5.3（新发现：边界句的 PC/INFO 说法与 kmain_verify 不符）
- §5.4 RESOLVED — F-c11ea9c749af — "段拷贝 → J1 vaddr−paddr 相等 → 可证：L3c/L4"

## Probes
- 前置缺口: §5.4 M1–M13（§5.2 又见 M2/M10/M12）在本大纲内没有定义行，无法核对哪些机制已被覆盖；需在 §5.4 补一行 M 行清单，或删去具体 M 编号只留覆盖状态。
- 未读懂处: §5.2 边界句「arch `link.ld` 形态无生产读者」中的 arch link.ld 指哪一种脚本、为何无生产读者，在本大纲内无法确定。
- 回读: §5.1 → §5.2 → §5.3 → §5.4 顺序成立，依赖边 §5.4 → §5.1/§5.2/§5.3 成立；§5.2「见正文 §5.2」是自指引，写正文时宜改成具体表名或锚点。
- 锚点核对: §5.1/§5.2/§5.4 锚点均为源码中存在的 #[test]；§5.3 的 main 与 kmain_verify 非 #[test]，但同节 test_higher_half_trait_is_implementable 是 #[test]，满足 C1.8(d)。
- 结构判定: 无 H1–H3 命中；最强结构风险是 §5.3 的 PC 边界句与同节锚点不一致，已作为 [P2] 报出。

SUBAGENT WORK END
