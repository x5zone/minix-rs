<!-- wf5 {"body_sha": "66a09d4d6ebef1cc109d51494895140e16887148715252431af6b709ea3daa88", "commit": "7cb8efa0f004b52b0f1da2b8c8e31af97e6d7799", "dispatch": "ses_wf502highebodych304refere46637031d98e", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r04-c8c560b4/artifact/body-ch34-958d7337.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r04-c8c560b4/reference.prompt.md": 1.0}, "role": "reference", "round": "r04", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "df744ef5ad3eed17d13eb2edfb86a4a16939ec2f1c3871287a61d73c6ad045a6"}} -->
## Findings
- [P3] §3.0 — 缺术语速查：`wire`、`delta`、`v1 arena`、`kmain_verify` 首次出现处都没有定义或指针（`delta` 到 §4.4 才定义），`L0–L10` 的清单也只在 §5.2（§4.1 用 L1/L3b/L6a/L6b/L8 时没有指针）。 — 最小修法：在 §3.0 或两处术语表补一张速查表（缩写、一句含义、定义节）。 — 依据: outline-ch34:§本质 / 大纲原则
- [P3] §3.5 — 三档判据表的前两行只按「三量整除」判档，漏了上面代码里的 `preferred.supported()`/`fallback.supported()`；首选或回退不受支持时，表给出的粒度与代码分支不一致。 — 最小修法：第一、二行各补「且对应档受支持」，或给表头注明该前提。 — 依据: outline-ch34:§3.5
- [P3] §4.3 — Step 编号在同一篇里有三种范围（「Step 0–4」、「本节展开 Step 1–3」、「常规 Step 1–4」），Step 0 只出现一次且没有名称、定义或落点。 — 最小修法：统一成 Step 1–4，或补一句 Step 0 的内容并指向 01 篇 §4.1。 — 依据: outline-ch34:§4.3/4.4 建根与成对跳转
- [P3] §4.3 — 「见本节末『若 `kern_virt == kern_phys` 时照做 Step 2』的推演」引的标题不存在：实际标题是「两处反例：恒等映射只覆盖可用内存；`kern_virt == kern_phys` 时照做 Step 2」。 — 最小修法：按实际标题引用，或给那一段加一个可检索的小标题。 — 依据: outline-ch34:§4.3/4.4 建根与成对跳转
- [P2] §4.6 — C 对照没有落大纲给本单元的两个代码锚点 `multiboot_init`/`pre_init`：启动顺序句与阶段表的 C 列都只写裸符号，参考读者无法从断言跳到 C 源。 — 最小修法：在启动顺序句上补 `[multiboot_init](minix3/minix/kernel/arch/i386/head.S)` 与 `[pre_init](minix3/minix/kernel/arch/i386/pre_init.c)`。 — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照

## Verdicts
- §3 OK — 依据: code:§Ch3. 决策清单、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §3.0 OK — 依据: outline-ch34:§本质 / 大纲原则
- §3.1 OK — 依据: outline-ch34:§3.1、fact:fact#F1
- §3.2 OK — 依据: outline-ch34:§3.2、fact:fact#F4
- §3.3 OK — 依据: outline-ch34:§3.3
- §3.4 OK — 依据: outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 依据: outline-ch34:§3.5
- §3.6 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.7 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §3.8 OK — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- §失败现场： OK — 依据: outline-ch34:§构件声明
- §4 OK — 依据: code:§Ch4. 衔接声明、outline-ch34:§Ch4 大纲（实现详解）
- §4.0 OK — 依据: outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F1
- §4.2 OK — 依据: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4
- §4.3 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转
- §4.4 OK — 依据: outline-ch34:§4.3/4.4 建根与成对跳转
- §4.5 OK — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照
- §4.6 OPEN — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照

## Probes
- 缺数字: §4.3 Step 0 — 正文写「Step 0–4」，但 Step 0 在本篇没有名称、定义或落点（Step 1–3 展开，Step 4 指到 01 篇）。
- 回读: §3.7 的表要先跳到 §3.8/§4.5 才认识 `arch_boot_finish`、`resume_after_v1_decode`、`resume_additive`。
- 结构判定: 两章的「小结/术语」都是最后一节下的四级标题（§失败现场： / §4.6），按标题找速查项会先落到失败现场或对照节。

SUBAGENT WORK END
