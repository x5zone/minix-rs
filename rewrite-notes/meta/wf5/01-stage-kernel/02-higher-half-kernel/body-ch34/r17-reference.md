<!-- wf5 {"body_sha": "4e24a3d4bf9667c1b6d145f297db19fef0e179235aab4cff136dd522a13240c9", "commit": "e73e335e5ed5b1ff52b082f095922a2433d8ddc7", "dispatch": "ses_wf502highebodych317refere6815457f139b", "reads": {"prompt/briefs/reference.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r17-85e95bc9/artifact/body-ch34-08a0e85d.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r17-85e95bc9/reference.prompt.md": 1.0}, "role": "reference", "round": "r17", "rules": "96a31eba71f10e3f", "unit": "body-ch34", "upstream": {"code": "9d7f03e968225039f59a4cc0bbaa74f3ae7a39173c7eb86733bc8b605881fffb", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "0b2bb889db9d1f630ac32e705d4409e6ffed5f19ad9cfed23297cba93a1e5884"}} -->
## Findings
- [P3] §3.2 — 大纲把 `segment_iter` 列为本节代码锚点，正文只在 `vm_server.rs` 调用点的括注里提到它、没有链接或落点（唯一的定位在 §失败现场的复算命令），参考读者从「解析入口归属」跳不到源码。 — 在 §3.2 首段补 `[segment_iter](os/libs/minix-elf/src/lib.rs:fn segment_iter)`。 — 依据: outline-ch34:§3.2
- [P3] §3.1 — 「外部装载器（boot-shim 的两个 helper）」只点名了 `compute_kernel_layout`，第二个 helper 没有名字，读者对不上是哪两个。 — 点名两个（如 `compute_kernel_layout` 与 `load_segments_into_phys_memory`），或删去「两个」只留已点名的那个。 — 依据: code:§Ch4. 衔接声明

## Verdicts
- §3 OK — outline-ch34:§本质 / 大纲原则、code:§Ch1. 核心抽象；章首段与八节骨架对得上，J1–J4 的落点声明在 §3.0 给出。
- §3.0 OK — outline-ch34:§构件声明、code:§Ch2. 四条不变量；问题入口、阅读基础与缩写表齐全，定义节抽查 §4.1 的 `RamAuthority` 与 §4.4 的 `delta` 都能落地。
- §3.1 OK — outline-ch34:§3.1、fact:fact#F1、code:§Ch1. 核心抽象；三形态判据、六行登记表、取舍表与四个量的字段对应表都在（P3 见 Findings）。
- §3.2 OK — outline-ch34:§3.2、fact:fact#F4、code:§Ch3. 决策清单；五个 crate 与五类用途、12 个错误变体分组、字段偏移表和两版装载器对照齐全（P3 见 Findings）。
- §3.3 OK — outline-ch34:§3.3、fact:fact#F1、code:§Ch3. 决策清单；栈顶派生、两个栈的区分与栈空间算式都可按节查到。
- §3.4 OK — outline-ch34:§3.4、code:§Ch3. 决策清单、code:§Ch2. 四条不变量；`HugePages` 成员、四条理由与否决表齐全。
- §3.5 OK — outline-ch34:§3.5、fact:fact#F1、code:§Ch3. 决策清单；选页阶梯、四档判据表、收口与 ASSERT 的因果链完整。
- §3.6 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量；J3 四步建表次序、两类建根者与 `AlreadyMapped` 安全阀都有落点。
- §3.7 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch3. 决策清单；Safety 三条与表行的对应写明，三架构实现分支的计数差异也交代。
- §3.8 OK — outline-ch34:§3.6/3.7/3.8 映射与跳转契约、code:§Ch2. 四条不变量；两条接收路径的分工、合流点与不重建根的理由齐全。
- §失败现场： OK — outline-ch34:§构件声明、fact:fact#F1；两条复算命令分别指到链接形态与解析器。
- §小结 OK — outline-ch34:§构件声明；四条回收覆盖 §3.1–§3.8（大页单列）。
- §术语 OK — outline-ch34:§构件声明；六个术语都在正文有展开处。
- §4 OK — outline-ch34:§Ch4 大纲（实现详解）、code:§Ch4. 衔接声明；章首段陈述实现顺序，七节加 4.5.1 与大纲对应。
- §4.0 OK — outline-ch34:§构件声明、code:§Ch4. 衔接声明；两条入口的定位、失败回指第 3 章与阅读基础（含 §3.4–§3.6）齐全。
- §4.1 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F1、code:§Ch4. 衔接声明；三份脚本的 AT() 算式、段读法与五处差异都可查到。
- §4.2 OK — outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放、fact:fact#F4、code:§Ch3. 决策清单；五道校验、布局计算、摆放与缓冲区孪生的对照完整。
- §4.3 OK — outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch2. 四条不变量、fact:fact#F3；Step 1–4 与 2b/2c 的窗口来源、标志、缓存属性、设备窗口几处清单都可查。
- §4.4 OK — outline-ch34:§4.3/4.4 建根与成对跳转、code:§Ch3. 决策清单；三份 asm、`delta` 两条通路、步骤对照表与三条实现约束齐全。
- §4.5 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F3、code:§Ch4. 衔接声明；路径块、状态表与 4.5.1 的架构表、构建形态说明都在。
- §4.6 OK — outline-ch34:§4.5/4.6 完整路径与 C 对照、fact:fact#F3、code:§Ch2. 四条不变量；阶段对照表的 J1–J4 列与 C 侧机制处置表齐全。
- §小结 OK — outline-ch34:§构件声明；三条回收 J1–J4 与三架构差异的收束。
- §术语 OK — outline-ch34:§构件声明；四个术语与正文用法一致。

## Probes
- 缺数字: §4.3 的 `BOOT_PT_BUMP_PAGES = 1024` 页与 `PT_BUMP_PAGES = 256` 页没有给单页字节数（全篇未出现 `BUMP_PAGE_SIZE`），页表分配预算换不成实际容量。
- 回读: §3.3 的栈顶算式依赖 §3.1 的首段 VMA 约定（x86_64 的 `kern_virt_base` 是首段 VMA，不等于 `KERNEL_HIGH_BASE`）和 §3.5 的 2 MiB 收口，单读 §3.3 会以为 `kern_virt_base` 就是脚本常量。
- 结构判定: Ch3 的八节 + 失败现场 + 小结 + 术语与 Ch4 的七节 + 4.5.1 + 小结 + 术语都齐，Ch4 没有失败对照（归 Ch3）。

SUBAGENT WORK END
