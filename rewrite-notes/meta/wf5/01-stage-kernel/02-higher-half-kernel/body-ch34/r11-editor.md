<!-- wf5 {"body_sha": "fb299dc94b9f8c505316b6c0cbddda536c8f7334372a9dd2515e1d0c6174f949", "commit": "bd959db93e68a35cbf0155889b1fab18911f4c2d", "dispatch": "ses_wf502highebodych311editor5903b5bcfccb", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r11-1a97ccc1/artifact/body-ch34-c731d59a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r11-1a97ccc1/editor.prompt.md": 1.0}, "role": "editor", "round": "r11", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §3.7 — 表后段「栈顶只从 `kinfo.kern_stack_top()` 派生，避免第二个来源与 `kinfo` 不一致」与上方 Safety 段末「栈顶只从 `kinfo.kern_stack_top()` 派生，与 `kmain` 收到的启动信息同源」重复，同一节把同一件事讲了两次。 — 删去表后句的前半，只留「16 字节对齐由 `boot_validate_and_prepare` 预检（见上表第 4 行）」。 — 依据: §3.7
- [P3] §4.3 — 「本仓生产链不存在那条 BIOS 链，此处指 C 侧语义的统一，不是本仓有一条 BIOS 产线」把「本仓没有 BIOS 链」说了两遍，读起来像在回应质疑而不是给读者信息。 — 压成一句「`CR0.PG` 的置位沿 C 的写法；本仓生产链不会遇到固件未开分页的情形」。 — 依据: §4.3
- [P3] §4.4 — 「内核代码与垫片一起在低地址执行」用「垫片」指 boot-shim，全篇其余处都写 shim/boot-shim，而同节「psABI 垫片」又用同一个词指 8 字节栈调整，同一个词承担两个概念。 — 改为「内核代码与 boot-shim 一起在低地址执行」。 — 依据: §4.4
- [P3] §4.5 — §4.5.1 的 aarch64 摘录注释写「盘面产物」「开翻译」，§4.5.1 末段也写「盘面产物」，而正文的通行说法是「镜像产物」「开分页」，读者要在两套名字之间换算。 — 统一为「磁盘镜像产物（fw-aarch64-uefi-recv）：boot-shim 建表、开分页……」，并把末段的「盘面产物」一并改掉。 — 依据: §4.5

## Verdicts
- §3 OK — 对照 outline-ch34:§本质 / 大纲原则、code:§Ch3. 决策清单
- §3.0 OK — 对照 outline-ch34:§本质 / 大纲原则、code:§Ch3. 决策清单
- §3.1 OK — 对照 outline-ch34:§3.1、fact:fact#F1、code:§Ch3. 决策清单
- §3.2 OK — 对照 outline-ch34:§3.2、fact:fact#F4、code:§Ch3. 决策清单
- §3.3 OK — 对照 outline-ch34:§3.3、fact:fact#F1、code:§Ch2. 四条不变量
- §3.4 OK — 对照 outline-ch34:§3.4、code:§Ch3. 决策清单
- §3.5 OK — 对照 outline-ch34:§3.5、code:§Ch2. 四条不变量、fact:fact#F1
- §3.6 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch3. 决策清单
- §3.7 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch4. 衔接声明
- §3.8 OK — 对照 outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch3. 决策清单
- §失败现场： OK — 对照 outline-ch34:§3.1、code:§Ch2. 四条不变量
- §小结 OK — 对照 outline-ch34:§Ch3 大纲（Rust 设计决策）
- §术语 OK — 对照 outline-ch34:§构件声明、outline-ch34:§Ch3 大纲（Rust 设计决策）
- §4 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明
- §4.0 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、code:§Ch4. 衔接声明
- §4.2 OK — 对照 outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4
- §4.3 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量
- §4.4 OK — 对照 outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch4. 衔接声明
- §4.5 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、code:§Ch4. 衔接声明
- §4.6 OK — 对照 outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F2、fact:fact#F3
- §小结 OK — 对照 outline-ch34:§Ch4 大纲（实现详解）
- §术语 OK — 对照 outline-ch34:§构件声明

## Probes
- 可删句: §3.2 段末「畸形段以 `Err` 浮出，调用方须在第一个 `Err` 短路，否则仍会继续遍历坏镜像」——同段前半已写「调用方必须在第一个 `Err` 上短路」并点了两处调用方，末句只是重复。
- 回读: §4.3 的 Step 1 六条要读第二遍才分清哪两条是判据、哪四条是配套说明，首读时「六条」与下面的子列表对不上号。
- 结构判定: Ch3 的章首段、失败对照、小结、术语与 Ch4 的章首段、术语都按 doc-review 的按章判据落位，没有以别名保留声明不需要的构件。

SUBAGENT WORK END
