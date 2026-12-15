<!-- wf5 {"body_sha": "4ea9e82c04b9494a8b8dc34c92c990cc1844f3b1e1257b7c1551b01fae824ae3", "commit": "1062c8ceb2e848684caac97b94f207f31225cc30", "dispatch": "ses_wf501bootbodych316beginn6e310717d2a7", "reads": {"prompt/briefs/beginner-me.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r16-5e5dee8b/artifact/body-ch34-8f0902c5.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r16-5e5dee8b/beginner-me.prompt.md": 1.0}, "role": "beginner-me", "round": "r16", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "52922c3a6dc02255872a2d980efc97d56fbd78eb7e3fcd7f02121583f9452c38", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "3d430346d8b0d56c61434baeb129d9fe22137740f2297e15dea03ce9616a4ec2"}} -->
## Findings
- [P2] §3.2 — `bump` 在 §3.2.3.1 的 wire 字段表（`bump_base`/`bump_next`/`bump_end`）首次出现，直到 §3.4.2 才解释它是从物理区间起点向上取页的线性分配器，中段大量「bump 池/游标」只能猜 — 首次出现处加一句释义并回指 §3.4.2 — 依据: outline-ch34:§3.2, outline-ch34:§3.4
- [P2] §3.4 — 第 292 行「当前所有已接线内核镜像的链接布局与 VMA=LMA 的 QEMU 测试内核都不存在…内核段」把两个主语并进一句，要回读才能断清 — 拆成两句，或改成「无论…还是…，都不存在…」 — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- [P3] §3.2 — 第 59 行把 C 的 `kinfo` 叫「全局变量」，而 fact#F1 与本文 §4.7 第 816 行都叫「暂存 kinfo」，读者会问「全局变量为何还要复制到全局副本」 — 改为「`pre_init.c` 文件作用域的暂存 `kinfo`（不是最终 `.usermapped` 全局副本）」 — 依据: fact:fact#F1
- [P3] §3.2 — 第 140 行说「C 侧至少四个活读取点」，随后列出的 dmp_kernel、procfs、pci 与 VM 四个文件共七个路径，计数对不上 — 改成「至少四处消费面」或逐文件计数 — 依据: code:§Ch3. 决策清单
- [P3] §3.2 — 第 116、117、119、120 等多处锚点写成 `[路径:fn 符号](路径)`，渲染后正文是一长串路径；doc-review 的正典是可见文本只写符号名 — 统一为 `[符号](路径)`，如 `[register_panic_diagnostic](os/kernel/src/lib.rs)`
- [P3] §3.4 — 第 286–288 行讲链接脚本时没有 `[symbol](path)` 锚点，且写链接脚本名 `__k_unpaged__kern_unpaged_start/end`，而 C 代码与 fact#F5 用 `_kern_unpaged_start/end`（unpaged 目标经 objcopy 前缀后才是前者） — 补 kernel.lds 与 pre_init.c 两个锚点，并一句话交代两套名字的对应 — 依据: fact:fact#F5
- [P3] §3.4 — 第 336 行（§3.4.3）用「Option 区分不出算对的槽号与算错一位的槽号」回答「为什么不用 Option 保留」，这不是 Option 特有的问题，真正理由是下一段的两侧都不再需要该值 — 删掉这句，或改成「Option 只表达有无，槽号对错仍靠生产/消费两侧的断言」
- [P3] §4.2 — 九动作表的列名「失手」不是常用词，读者要先猜它指失败出口 — 改成「失败出口」或「异常出口」（与大纲的「实现级异常出口」一致） — 依据: outline-ch34:§4.2
- [P3] §4.4 — 第 691 行括号里再次解释 `a0`/`a1`，与 §4.1 第 534 行重复，同一限定条件付两次钱 — §4.4 只写「入口约定见 §4.1」 — 依据: outline-ch34:§4.4

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:pre
- §3.2 OPEN — 依据: outline-ch34:§3.2, outline-ch34:§3.4
- §3.3 OK — outline-ch34:§3.3, code:§Ch2. 四条不变量
- §3.4 OPEN — 依据: outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OK — outline-ch34:§3.6, fact:fact#F3
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch2. 四条不变量
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OK — outline-ch34:§4.1, code:§Ch4. 衔接声明
- §4.2 OK — outline-ch34:§4.2, fact:pre
- §4.3 OK — outline-ch34:§4.3, code:§Ch3. 决策清单
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OK — outline-ch34:§4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖, code:§Ch4. 衔接声明
- §4.4 OK — outline-ch34:§4.4, code:§Ch1. 核心抽象
- §4.5 OK — outline-ch34:§4.5, code:§Ch4. 衔接声明
- §4.6 OK — outline-ch34:§4.6, code:§Ch4. 衔接声明
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — outline-ch34:§4.8, code:§Ch4. 衔接声明
- §4.9 OK — outline-ch34:§4.9, code:§Ch4. 衔接声明

## Probes
- 未读懂处: §3.4.1 第 292 行「当前所有已接线内核镜像的链接布局与 VMA=LMA 的 QEMU 测试内核都不存在…」一句，主语并列过长，读三遍才断清。
- 术语卡点: `bump` 到 §3.4.2 才有解释；`DTB` 在 §3.1 第 23 行首次出现也未展开。
- 可删句: §4.4 第 691 行括号内对 `a0`/`a1` 的解释与 §4.1 第 534 行重复。
- 回读: §3.2.1 第 132 行从「10 个语义字段」突然跳到「外部面还包括两种控制台」。
- 结构判定: Ch3/Ch4 的章首段、Ch3 失败对照、两章小结与 Ch4 阅读顺序都在位；卡点集中在长句与术语首次出现。

SUBAGENT WORK END
