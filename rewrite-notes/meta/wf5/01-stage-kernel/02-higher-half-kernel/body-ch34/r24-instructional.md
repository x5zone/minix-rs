<!-- wf5 {"body_sha": "4cca102dfbf16a7d55c414d333d89b2ccc9dd57efee958d421c9477e02bce14a", "commit": "7dabf5c42f83b54dd3a49bfd0f5a017d9963a2f7", "dispatch": "ses_wf502highebodych324instru7141362e24a1", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r24-e5c49c98/artifact/body-ch34-bb1cec55.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r24-e5c49c98/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r24", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch34", "upstream": {"code": "5680681a282b687c08fdb2a3fa3895c13a939b68661701e674b6e778bf74e70a", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "983db3a2d921b9e33f99b2179bec6b7a011f5fa935718d9e0e2b4c5f7cac3f01"}} -->
## Findings
- [P3] §4.1 — 「把 `.srodata`/`.sdata2` 归入 `.rodata`、`.sdata` 归入 `.data`、`.sbss` 归入 `.bss`，注释写明落到 `.bss` 会丢掉文件内容」让「会丢掉文件内容」紧贴 `.sbss` 归入 `.bss`，读者会以为零初始化的 `.sbss` 进 `.bss` 会丢文件内容（源码注释说的是 `.srodata`/`.sdata2` 若落 `.bss` 才丢内容） — 把该分句移到 `.srodata`/`.sdata2` 子句之后，或改写为「前两者若落到 `.bss` 会丢掉文件内容」 — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放

## Verdicts
- §3 OK — 对照 outline-ch34:§Ch3 大纲（Rust 设计决策）、outline-ch34:§构件声明、fact:fact#F1
- §3.0 OK — 对照 outline-ch34:§本质 / 大纲原则、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F1、code:§Ch3. 决策清单
- §3.2 OK — 对照 outline-ch34:§3.2、fact:fact#F4、code:§Ch2. 四条不变量
- §3.3 OK — 对照 outline-ch34:§3.3、fact:fact#F1、fact:fact#F3
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch2. 四条不变量、fact:fact#F1
- §3.6 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.7 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch4. 衔接声明
- §3.8 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch3. 决策清单
- §失败现场： OK — 对照 outline-ch34:§构件声明、outline-ch34:§3.1
- §小结 OK — 对照 outline-ch34:§构件声明、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §术语 OK — 对照 outline-ch34:§构件声明、outline-ch34:§3.4
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、outline-ch34:§本质 / 大纲原则
- §4.0 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明
- §4.1 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F1
- §4.2 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4、code:§Ch2. 四条不变量
- §4.3 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量、fact:fact#F3
- §4.4 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch4. 衔接声明
- §4.5 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F2、fact:fact#F3
- §4.6 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F3、outline-ch34:§本质 / 大纲原则
- §小结 OK — 对照 outline-ch34:§构件声明、outline-ch34:§4.5/4.6 完整路径与 C 对照
- §术语 OK — 对照 outline-ch34:§构件声明、outline-ch34:§4.3/4.4 建根与成对跳转

## Probes
- 未落地前置: §4.4 的 `delta` 判据依赖 §3.1 形态表与 §4.3 Step 2 守卫，§4.0 阅读基础只列 §3.4–§3.6，跳读时须回补 §3.1/§3.3/§3.8。
- 结构判定: Ch3 章首段—八节—失败现场—小结—术语与 Ch4 章首段—§4.0–§4.6—小结—术语均对上 outline-ch34:§构件声明；三架构对照段均有共同语义落点。
- 可删句: §4.5 两处「本节只把装载、建根、跳转三步接起来」相隔一行重复，可留一处（已属豁免项，仅记录）。
- 回读: §4.3 Step 1 清单条目数与「按六条交代」的计数、§4.5.1 长段需要回读（已属豁免项，仅记录）。
- 新概念依赖: §3.0 速查表先给 wire/delta/BootReport 等名称，§3.1–§3.8 按链接形态→解析器→栈顶→大页→跨距→建根→跳转→接收依次落点，顺序成立。

SUBAGENT WORK END
