<!-- wf5 {"body_sha": "1ff75221350e14d7ba2f8560a25e60fa5212141d4906a213defbc748c80bcd8e", "commit": "fce5ba42c3ba59f82bdf40e81f3972fe7bef874a", "dispatch": "ses_wf502highebodych301instru03d6939ef4c3", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r01-a8a74c30/artifact/body-ch34-29bf813c.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r01-a8a74c30/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r01", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "df744ef5ad3eed17d13eb2edfb86a4a16939ec2f1c3871287a61d73c6ad045a6"}} -->
## Findings
- [P1] §4 — 大纲「构件声明」把 Ch4 的失败对照声明为「无」（outline 第 14 行），正文 §4.6 之后仍保留「失败现场如下」段与复算命令（正文 1147–1160 行），等于以别名保留声明不需要的构件。 — 删除该段及其复算块，或只把跳转契约相关的复算改成 §4.4 的行内说明；target/脚本错配的诊断不入 Ch4。 — 依据: outline-ch34:§构件声明
- [P2] §3.7 — 前置条件表实际有 5 行（第 4 行是「栈顶 16 字节对齐」、第 5 行才是「只调用一次」），正文却写「按顺序对上这三条（第 1、2、4 行）」并称第 3 行为返回类型。 — 改为「第 1、2、5 行」，并单独说明第 4 行是对齐前提。 — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- [P2] §3.4 — 大纲要求讲清「split_huge 也归 HugePages」并把它列为学会目标，正文只在 Paging 成员清单里出现一次 split_huge，trait 摘录与取舍表都没有它，读者无法完成该目标。 — 补一句 split_huge 归 HugePages 的理由并在摘录中列出，或从大纲删掉这一项。 — 依据: outline-ch34:§3.4
- [P2] §3.0 — J1–J4 在问题入口被当作全章纲，后文只给 J3（§3.6）与 J4（§3.8）落点，J1/J2 再未点名；大纲要求 J1 落 §3.1、J2 落 §3.3/§3.5。 — 在 §3.1/§3.3（或 §3.5）加 J1/J2 标记，或在 §3.0 给出四条落点索引。 — 依据: outline-ch34:§本质 / 大纲原则
- [P2] §4.1 — 「R4 之前 x86_64 工件的……旧工件的 readelf……本轮把三份脚本的归并补齐后，PT_LOAD 从 5 个回到 4 个」是修复史与轮次叙事。 — 改成一般结论（孤儿节落在收口前后的两种后果），把 R4/旧工件/本轮/986 节/5→4 的取证移入 meta。 — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- [P2] §4.6 — C 对照只给机制表，没有大纲要求的 C 启动顺序 multiboot_init→pre_init→kmain，也没有点明「pre_init 的映射先于开分页」；multiboot_init 在本切片一次未出现。 — 在 §4.6 表后补这两点，或加一行「启动顺序」对照。 — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照
- [P3] §3.2 — D2-01 未检查加法与「Err 项不静默跳过」的限定在同节近乎逐字出现两遍（next() 摘录前后各一次）。 — 保留摘录后的一处，删掉摘录前的重复。 — 依据: outline-ch34:§3.2
- [P3] §3 — 章首段说「本章按三条线展开」，但本章有 §3.1–§3.8 八节，大页能力、跨距收口与建根/跳转都不在那三条线里。 — 把三条线扩成与八节一致的概述，或改成不承诺条数的说法。 — 依据: outline-ch34:§Ch3 大纲（Rust 设计决策）

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（Rust 设计决策）；另有 [P3] 记录（章首三条线）。
- §3.0 OPEN — 依据: outline-ch34:§本质 / 大纲原则
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F1、code:§Ch2. 四条不变量；无发现。
- §3.2 OK — 对照 outline-ch34:§3.2、fact:fact#F4；另有 [P3] 记录（重复限定）。
- §3.3 OK — 对照 outline-ch34:§3.3、code:§Ch3. 决策清单；无发现。
- §3.4 OPEN — 依据: outline-ch34:§3.4
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch3. 决策清单；无发现。
- §3.6 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量；无发现。
- §3.7 OPEN — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.8 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量；无发现。
- §失败现场： OK — 对照 outline-ch34:§构件声明；无发现。
- §4 OPEN — 依据: outline-ch34:§构件声明
- §4.0 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）；无发现。
- §4.1 OPEN — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- §4.2 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4；无发现。
- §4.3 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量；无发现。
- §4.4 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量；无发现。
- §4.5 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、code:§Ch4. 衔接声明；无发现。
- §4.6 OPEN — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照

## Probes
- 未落地前置: §3.2 需要读者懂 ELF 程序头与文件偏移，§3.0 的前置基础只列了第 2 章布局与 Rust trait/泛型/const。
- 依赖图: §3.1 → §3.3/§3.5（栈顶与跨距）→ §3.6/§3.7 → §3.8；§3.2 → §4.2 → §4.3 → §4.4 → §4.5。
- 引入顺序: §3.1–§3.8 与大纲同序；§3.3 对 §3.5 的前向引用已显式标注，可接受。
- 节序建议: 维持 §3.1→§3.8；§3.4 先于 §3.5 是必要的（§3.5 的粒度阶梯读 HUGE_PAGE_SIZE）。
- 负荷: §4.1 的孤儿节长段与 §4.5（约 147 行）最重；前者建议外移。
- 结构判定: Ch3 的「小结」「术语」挂在「失败现场」之下（####），层级上像它的子节，而非章级收尾。

SUBAGENT WORK END
