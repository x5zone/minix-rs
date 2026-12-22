<!-- wf5 {"body_sha": "4a8392dc53b9192bae32606c0b826ed27c752df56090293cfe9057b0669d9a43", "commit": "264cd4a70fe0ad47daff8f922dd87bbdaf3267a5", "dispatch": "ses_wf502higheoutline07readerd65b9cb0a211", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/outline-ch5/r07-0209bd95/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r07", "rules": "96a31eba71f10e3f", "unit": "outline-ch5", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4"}} -->
## Findings
- （无）

## Verdicts
- §02-higher-half-kernel — Ch5 大纲 OK — §02-higher-half-kernel — Ch5 大纲, code:§Ch2. 四条不变量
- §本质 / 大纲原则 OK — §02-higher-half-kernel — Ch5 大纲, code:§Ch2. 四条不变量
- §构件声明 OK — §02-higher-half-kernel — Ch5 大纲, code:§Ch4. 衔接声明
- §Ch5 大纲（测试） OK — §02-higher-half-kernel — Ch5 大纲, fact:fact#F1
- §5.1 OK — fact:fact#F4, §02-higher-half-kernel — Ch5 大纲
- §5.2 OK — fact:fact#F1, code:§Ch2. 四条不变量
- §5.3 RESOLVED — F-23f8b15b31cf — "riscv64 的低地址入口通路必在高半"
- §5.4 OK — code:§Ch2. 四条不变量, fact:fact#F3

## Probes
- 盲重建: 只凭本质与构件声明重建的章节骨架是 宿主单测 → 布局断言 → 真机门链 → J1–J4 反查表，与实际四节一致。
- 依赖边: Ch5.1 → Ch5.4、Ch5.2 → Ch5.4、Ch5.3 → Ch5.4（三层证据都是反查表的输入，边全部前向）。
- 节序对比: §5.1 / §5.2 / §5.3 / §5.4 的实际位置都等于依赖图要求的位置，分叉后果：无。
- 读者问句: §5.1 的「哪一步只由真机链证明」要到 §5.3 与 §5.4 才展开；§5.1 自身已给边界例子，不算使用先于定义。
- 越界: 无——逐节看 §5.1–§5.4 都停在测试与证据，没有把机制正文搬进本章，J1–J4 也都在 §5.4 落了映射。
- 盲重建分歧: 无（重建结构与实际节序一致，没有可指的坐标）。
- 回读: §5.3 的 SP/PC/FP 五条判据与 os/kernel/src/lib.rs 的 kmain_verify 逐条对过，一致。
- 锚点: §5.1、§5.3、§5.4 的 os/ 锚点都在源码里存在（grep 核对）。
- 未读懂处: §5.2「自引导面的期望值」里的「自引导面」在本单元材料里没有定义，分不清指 bootface 还是 SelfBootParams。
- 可删句: §5.1 边界的「32 位 PageSize::None 臂宿主不可达」与 §5.4 不可证项重复，若前文已立此限制可只留 §5.4。

SUBAGENT WORK END
