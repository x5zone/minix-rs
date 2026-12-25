<!-- wf5 {"body_sha": "421585ca0da9a82d71e85e94614b5b285df2736dcd09a3d39cdb3ca5aeec71ae", "commit": "9f6de40c0e22b4cb57b4bedc7326f0de4c0cd192", "dispatch": "ses_wf502highebodych320design29326de817ee", "reads": {"prompt/briefs/design-critic.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/02-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/02-higher-half-kernel.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/02-higher-half-kernel-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r20-d6d35596/artifact/body-ch34-d062103a.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/body-ch34/r20-d6d35596/design-critic.prompt.md": 1.0}, "role": "design-critic", "round": "r20", "rules": "bd09d2a4b7ff84ca", "unit": "body-ch34", "upstream": {"code": "179299e21d51b55fcc1b3949a35f0e1d9b821b4317f22c61040c6c5e9d947afc", "fact": "42489747daf5b6899997e10e3a05acdb016fb66b1fd5d026e3bcefdddd0c5dd4", "outline-ch34": "d51b44baf4ec4d7d20b22545bdbe77a6f05cf17ca57b76d077483786ea03000b"}} -->
## Findings
- [P1] §3.1 — 大纲与设计 M-2 要求交代「三形态不合并为一份模板（合并模板 + build.rs --defsym 会新增生成层并须同步 check-layout 预期表与链接脚本测试）」，正文取舍表只有 AT()、载体单地址脚本、载体写 AT()、常量表达式四行，完全没有这个被否决的备选。 — 在 §3.1 取舍表补一行「合并三份脚本为一份模板 + build.rs --defsym | 否 | 新增生成层，须同步 check-layout.sh 的 L0 预期表、链接脚本对齐测试与 riscv64 符号解析；保留三份明文脚本」。 — 依据: outline-ch34:§3.1, code:§Ch3. 决策清单
- [P2] §3.2 — 设计 M-3 记录的关键 C 行为对照没有落点：C `loadfile` 跳过 `(p_flags & (PF_W|PF_X)) == 0` 的段，Rust `segment_iter` 对所有 `PT_LOAD` 无条件产出（三份 `.ld` 的 `.rodata` 是独立 PF_R-only 段，必须装载），正文只写 `p_flags` 装载内核时用不到，也没把「复用 C `loadfile`」列为被否决备选。 — 在 §3.2 迭代器段补一句说明该偏离与 `.rodata` 必须装载的原因，并在取舍表补「复用 C `loadfile` | 否 | 无对齐保证、错误不可测」一行。 — 依据: code:§Ch3. 决策清单, fact:fact#F4
- [P2] §3.6 — 大纲要求 M-10 讲清「单一 `init` 会断跨镜像游标」并列为学会目标，正文只写 `resume` 续游标、不重发页，未给出被否决的单一 `init` 方案及其后果。 — 在 §3.6 两条交接约束后补一句：若用单一 `init` 重置游标，会重新发出 boot-shim 已用于页表的页，所以换手入口只保留 `resume(base, next, end)`。 — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单
- [P2] §3.7 — 设计 J4 的失败形态有「返回地址留在旧栈」和「SP 低半」两项，正文只讲了前者（「把跳转函数写成返回 `()` 会怎样」），没有讲不换栈时 SP 留在入口低地址栈、切到进程根后低半恒等映射消失导致第一次压栈 fault 的失败。 — 在「把跳转函数写成返回 `()` 会怎样」后补一句 SP 落低半的后果与 QEMU 载体 `kmain_verify` 的 `sp_ok`/`sp_exact` 拦截。 — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- [P2] §4.5 — 副本落地的第一条原因写成「高半切换后那块内存在活动根里没有映射」与代码不符：`prepare_kernel_image_v1` 把 arena 窗口、`arch_boot_impl` 把调用者栈窗口都放进 Step 1 恒等窗口，发送侧存储在活动根里有映射；真实原因是发送侧存储不保证跨交接存活（`KernelInfo` 文档与 `store_kernel_info` 注释），且 v1 面 `arch_boot_resume_v1` 已把六块载荷解码进 `.bss`。 — 把该句改为「发送侧存储不保证在交接后继续有效（直接面是启动栈上的 `BootStorage`，v1 面是 boot-shim 侧存储），落进本镜像 `.bss` 才获得全运行期生命周期」。 — 依据: code:§Ch4. 衔接声明, code:§Ch3. 决策清单

## Verdicts
- §3 OK — 对照: outline-ch34:§Ch3 大纲（Rust 设计决策）, code:§Ch3. 决策清单
- §3.0 OK — 对照: outline-ch34:§构件声明, outline-ch34:§本质 / 大纲原则
- §3.1 OPEN — 依据: outline-ch34:§3.1, code:§Ch3. 决策清单
- §3.2 OPEN — 依据: code:§Ch3. 决策清单, fact:fact#F4
- §3.3 OK — 对照: outline-ch34:§3.3, code:§Ch3. 决策清单
- §3.4 OK — 对照: outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OK — 对照: outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OPEN — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch3. 决策清单
- §3.7 OPEN — 依据: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §3.8 OK — 对照: outline-ch34:§3.6/3.7/3.8 映射与跳转契约, code:§Ch2. 四条不变量
- §失败现场： OK — 对照: outline-ch34:§构件声明, outline-ch34:§3.1
- §小结 OK — 对照: outline-ch34:§构件声明, code:§Ch3. 决策清单
- §术语 OK — 对照: outline-ch34:§构件声明, outline-ch34:§本质 / 大纲原则
- §4 OK — 对照: outline-ch34:§Ch4 大纲（实现详解）, code:§Ch4. 衔接声明
- §4.0 OK — 对照: outline-ch34:§构件声明, outline-ch34:§Ch4 大纲（实现详解）
- §4.1 OK — 对照: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, code:§Ch3. 决策清单
- §4.2 OK — 对照: outline-ch34:§4.1/4.2 脚本落地与 ELF 摆放, fact:fact#F4
- §4.3 OK — 对照: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch2. 四条不变量
- §4.4 OK — 对照: outline-ch34:§4.3/4.4 建根与成对跳转, code:§Ch3. 决策清单
- §4.5 OPEN — 依据: code:§Ch4. 衔接声明, code:§Ch3. 决策清单
- §4.6 OK — 对照: outline-ch34:§4.5/4.6 完整路径与 C 对照, fact:fact#F3
- §小结 OK — 对照: outline-ch34:§构件声明, outline-ch34:§Ch4 大纲（实现详解）
- §术语 OK — 对照: outline-ch34:§构件声明, code:§Ch4. 衔接声明

## Probes
- 设计契约对照: 逐条核对 design.v4 的 M-1–M-11、J1–J4 与大纲 3.1–4.6 的讲什么与学会目标，定位到 M-2、M-3、M-10 与 J4 失败形态的落点缺口。
- 源码对账: 用 readelf -lW / readelf -SW 核对三架构产物（x86_64 PT_LOAD=4、span=0x400000、.eh_frame_hdr 与 .rodata 同段），并核对 loader.rs、minix-elf/lib.rs、lib.rs、higher_half.rs、bootface*.rs、paging*.rs 的实际实现。
- 架构一致性: 三架构建根、开分页、换栈差异（Step 2b/2c、TTBR0/TTBR1、CR3/satp、delta）与两处 [ARCH] 在文档、设计、代码三处文字一致。
- 未读懂处: §4.5「高半切换后那块内存在活动根里没有映射」与 Step 1 恒等窗口覆盖 arena/调用者栈的实现不符，已作为 finding 记录。
- 回读: §3.1 的 M-2 模板合并方案在正文与 §4.1 均无落点，已作为 finding 记录；其余链接脚本差异说明与 x86_64/aarch64/riscv64 实际脚本一致。

SUBAGENT WORK END
