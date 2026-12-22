<!-- wf5 {"body_sha": "cf7f16d18d7378ace732c4a24f0cf18ee8a472923dd8e56a5b6361ba250d2712", "commit": "cfe9c3331c9975b2729471d360726aff235089b9", "dispatch": "ses_wf502highebodych307instru4eeb4d2ff6b9", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r07-33446dcf/artifact/body-ch34-27c58fad.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r07-33446dcf/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r07", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §4.6 — 阶段对照表的 kmain 行给三架构都写「高半 VMA」，与 §4.5 状态表「测试载体：x86_64/aarch64 低地址」冲突，表又未限定只讲生产路径。 — 在表题或该行注明「生产路径；测试载体见 §4.5」。 — 依据: §4.5、outline-ch34:§4.5/4.6 完整路径与 C 对照
- [P3] §3.6 — 同一张根页表在正文叫「bootstrap 根」、术语表只收「自举根」，读者会当成两个概念。 — 首次出现写「自举根（bootstrap 根）」并统一，或术语表收别名。 — 依据: §3.6、§3.8、outline-ch34:§3.6/3.7/3.8 映射与跳转契约
- [P3] §4.1 — 「x86_64 这两条专属条目」没有点名是哪两条（前文有 `.ap_early_entry`/`.ltext` 的收集与缺 `OUTPUT_ARCH` 两组）。 — 写出两条的名字，或删去该短语逐条点名。 — 依据: §4.1、outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放
- [P3] §4.5 — §4.5.1 的「交接值」列混装入口寄存器、表址通道与模块来源，aarch64 直核行一格塞进入口约定、停机、DTB 来源、模块来源、表址通道五类事，查交接值时要跨过无关信息。 — 单元格只留入口值与 `x0 == 0` 的诚实停机，模块来源、表址通道与交叉引用移到表后一段。 — 依据: outline-ch34:§4.5/4.6 完整路径与 C 对照
- [P3] §3 — 「小结」「术语」是 `####`，在 §3 挂在「失败现场：」之下、在 §4 挂在 §4.6 之下，目录会把整章小结读成失败现场的子节。 — 升为 `###`（章级构件）。 — 依据: outline-ch34:§构件声明

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（Rust 设计决策）、code:§Ch3. 决策清单
- §3.0 OK — §3、outline-ch34:§构件声明
- §3.1 OK — outline-ch34:§3.1、code:§Ch2. 四条不变量、fact:fact#F1
- §3.2 OK — outline-ch34:§3.2、code:§Ch3. 决策清单、fact:fact#F4
- §3.3 OK — outline-ch34:§3.3、code:§Ch3. 决策清单
- §3.4 OK — outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5、code:§Ch2. 四条不变量、fact:fact#F1
- §3.6 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量、fact:fact#F3
- §3.7 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch3. 决策清单
- §失败现场： OK — §3.1、§3.2
- §4 OK — outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明
- §4.0 OK — §4、outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、code:§Ch2. 四条不变量
- §4.2 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4
- §4.3 OK — outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量
- §4.4 OK — outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量、fact:fact#F3
- §4.5 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照、code:§Ch4. 衔接声明
- §4.6 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:pre、fact:fact#F3

## Probes
- 未落地前置: §3.0 的缩写表未收 DM/EBS，§3.1 首段「建 DM」在表里查不到，读者到 §3.6 才见全称
- 结构判定: 八节次序与依赖一致；Step 编号源出 01 篇 4.1 节，§3.4 首次使用处可补一句出处
- 回读: §4.6 的阶段表与 §4.5 的状态表建议并读，前者概括生产路径，后者含测试载体

SUBAGENT WORK END
