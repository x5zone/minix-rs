<!-- wf5 {"body_sha": "e1fb8b347a436f2abc57a640d2f298d0e2e8d38fab64689495bf239ba477dffa", "commit": "9538dc61a0db0a3232c1b6e0951fc4d166b94597", "dispatch": "ses_wf501bootbodych108refere4de160324074", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r08-4211d44f/artifact/body-ch12-d88558eb.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r08-4211d44f/reference.prompt.md": 1.0}, "role": "reference", "round": "r08", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P2] §1.2 — 四条不变量表里 I3 的 `cstart` 与 I4 的 `BOARDVARNAME` 是判据的关键符号，却没有 `[symbol](path)` 锚点；§2.1/§2.3 也只把 `cstart()` 写成普通代码，读者从判据行无法定位源码 — 在 §1.2 的 I3/I4 行分别补 `cstart`（minix3/minix/kernel/main.c）与 `BOARDVARNAME`（minix3/minix/include/minix/const.h）的锚点 — 依据: §1.2, outline-ch12:§1.2, fact:fact#F2
- [P2] §2.2 — 排除说明用工作流术语“scope”指路，且“boot 循环归 06 篇”是全书唯一没有链接的篇章指引（02/03/08 篇在别处都有链接），读者无法据此跳到对应文档 — 改成“按篇章归属处理”，并给 06 篇补 `[06 篇](06-proc-init-boot-proc.md)` — 依据: outline-ch12:§2.2, fact:fact#非主线
- [P3] §1.1 — `.usermapped` 全局 `kinfo`/`kmess` 只写了节名与“全局”字样，没有挂到 `usermapped_data.c` 的全局定义，读者查“最终全局在哪定义”要自己搜 — 在 §1.1 首次提到 `.usermapped` 全局处补 `[kinfo](minix3/minix/kernel/usermapped_data.c:kinfo)` 与 `[kmessages](minix3/minix/kernel/usermapped_data.c:kmessages)`（`kmess` 别名见 glo.h） — 依据: fact:fact#F1, outline-ch12:§1.1

## Verdicts
- §1 OK — 对照 outline-ch12:§本质 / 大纲原则、fact:fact#F1：概述段一次给出三个接收对象、四条不变量与构造路径的入口，并指到 §1.1–§1.3。
- §1.0 OK — 对照 outline-ch12:§1.0：三问与范围边界完整，02/03 篇的出口写明。
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1：三对象的产生/消费/窗口逐个可查，`image[]` 不是 loader 载荷的定位清楚。
- §1.2 OPEN — 依据: §1.2, outline-ch12:§1.2, fact:fact#F2
- §1.3 OK — 对照 outline-ch12:§1.3、fact:fact#F2：对照表按架构给出引导器输入与接收形状，riscv64 行标“示意”。
- §1.4 OK — 对照 outline-ch12:§1.4：11 行自检表带“回指小节”列（缺项行标元信息），三问回收点写清。
- §2 OK — 对照 outline-ch12:§Ch2 大纲（C 实现）、fact:fact#F1：开篇点明“先两次 `memcpy`”的主线，进入代码不绕路。
- §2.0 OK — 对照 outline-ch12:§2.0、fact:fact#F1：签名、两次 `memcpy` 与源/目标/长度表可直接查。
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F2：I4→I2→I3 的展开序与代码顺序一致，三处节选各有结论。
- §2.2 OPEN — 依据: outline-ch12:§2.2, fact:fact#非主线
- §2.3 OK — 对照 outline-ch12:§2.3：五步清单行序与 §2.1 一致，每行带“出处节”。

## Probes
- 缺数字: §2.2 的字段表与 §2.1 的 I2 只给 `sizeof(kinfo.boot_procs) == sizeof(image)`，没有给出 `image[]` 的条目数（17，大纲把它归 06 篇）或两段字节数；核对形状要翻 `minix3/minix/kernel/table.c:image`。
- 回读: §2.2 首段用 I1/I2/I4 编号作字段表的列值，读者必须回 §1.2 查判据语义；表内没有一行判据摘要。
- 回读: §1.1 的“为什么暂存副本不能当最终全局”只答“要先复制到 `.usermapped`”，真正的窗口理由在 §1.2 的 I1，随机翻到 §1.1 要回跳一次。
- 随机抽检: §2.3 的五步表能直接回答两次 `memcpy` 的调用与顺序，不需要回读。
- 随机抽检: §1.3 的对照表按架构给出引导器输入与接收形状，riscv64 行标了“示意”，不会误当 C 实现。
- 结构判定: 两处 `#### 小结` 挂在 §1.4/§2.3 之下，章级目录看不到章小结；内容本身可读。
- 机械探针: `anchor-zero-check.py` 报 §1.4 有 4 个候选符号但 0 个锚点、`glo.h:image` 不可解析；前者是大纲标“无锚点”的自检表，后者是头文件变量声明不在解析器的定义模式里，均不是失效路径。

SUBAGENT WORK END
