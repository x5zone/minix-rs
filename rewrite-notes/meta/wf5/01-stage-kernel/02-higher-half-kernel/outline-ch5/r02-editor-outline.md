<!-- wf5 {"body_sha": "68eb247ed3b6cefee3de39d015bd93434d2f8e2cf511ffb4de9802fe87919d76", "commit": "075422d64fd72a8edb8ecc610770f9233ed8f109", "dispatch": "ses_wf502higheoutline02editorfba7f518edbe", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r02-5b2ce903/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r02", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- [P0] §5.3 — 违反「证据边界必须与锚点一致」：边界句说「x86_64/aarch64 的 PC 不进 PASS 判定只打印 INFO」，但本节锚点 `os/kernel/src/lib.rs:kmain_verify` 里 x86_64/aarch64 的 `pc_ok = pc_in_image`（PC 必须落在已装载镜像内，低地址进入是预期值），riscv64 才是 `pc_at_high`，源码没有 INFO 输出；design Ch2 的 J4 也写明「SP/PC/FP 断言」。 — 最小修法：改成「x86_64/aarch64 的 PC 判据是落在已装载镜像内，riscv64 要求 PC 在高半；J3 仍无独立断言」。 — 依据: §02-higher-half-kernel — Ch5 大纲, code:§Ch2. 四条不变量
- [P3] §5.2 — 违反「先定义后引用」：M2/M10/M12 被引用时，M1–M13 要到 §5.4 才定义，读者在 §5.2 不知道这些编号指什么。 — 最小修法：在本质节先给一行 M 编号索引，或把这三个证据写成机制名。
- [P3] §5.4 — 违反证据完备性：J4 行只列「三架构真机 SP/FP 路标与宿主 trait 签名测试」，design Ch2 J4 的判据是「三份 asm；`-> !`；SP/PC/FP 断言」，漏了 PC。 — 最小修法：J4 证据补 PC（x86_64/aarch64 落在镜像内、riscv64 在高半）。
- [P3] §5.1 — 违反边界表述的准确性：「宿主不执行按 `p_paddr` 写物理地址那一步」说得过宽，本模块的 `test_buffer_and_phys_loaders_share_segment_spans`（§5.4 也把它当锚点）就在宿主上调用 `load_segments_into_phys_memory`，只是把 `p_paddr` 指向已分配的宿主缓冲区。 — 最小修法：改成「宿主只把 `p_paddr` 指向已分配的宿主缓冲区，不覆盖真实物理内存」，或把边界限定在 §5.1 列出的 buffer 族测试。

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 RESOLVED — F-5d33a4afed9b — "本章大纲按三层证据组织：宿主单测、布局断言 L0–L10、真机门链；每条不变量落到可执行证据并标出边界。"
- §本质 / 大纲原则 OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §构件声明 RESOLVED — F-83b766832cd3 — "宿主单测：证明解析、装载仿真与建表在无硬件环境下的语义"
- §Ch5 大纲（测试） OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §5.1 OK — §02-higher-half-kernel — Ch5 大纲, §本质 / 大纲原则
- §5.2 RESOLVED — F-0b60cce54110 — "`os/kernel-image/src/gates.rs:bootface_layout_constants_are_pinned`、`os/kernel-image/src/gates.rs:bootface_bases_match_linker_scripts`"
- §5.2 RESOLVED — F-bfacc4d8c7a8 — "用一个具体失败串（L9 跨距 ≠ `KERN_SIZE`）讲哪层先红"
- §5.3 OPEN — 依据: §02-higher-half-kernel — Ch5 大纲, code:§Ch2. 四条不变量
- §5.4 RESOLVED — F-7b3fdbbfc230 — "J3 映射先于进入 → 只有代码审查与链尾真机路标（没有独立断言，不能单独证）"

## Probes
- 结构冗余: §5.1 边界与 §5.4 不可证清单重复登记「32 位 PageSize::None 宿主不可达」「坏 FDT 由 QEMU 先拒」两项；建议 §5.4 保留汇总，§5.1 只指路。
- 未读懂处: §5.2 边界「arch link.ld 形态无生产读者」指哪份文件、哪一种形态不明确。
- 回读: §5.2 的 L9 失败串与 §5.4 的 J2 行说的是同一条证据链，两处术语一致。

SUBAGENT WORK END
