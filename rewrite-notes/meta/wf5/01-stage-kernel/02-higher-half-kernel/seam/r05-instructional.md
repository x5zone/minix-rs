<!-- wf5 {"body_sha": "c942cdc3ddaa2de02717f2e7151df3a98679f220397215eaef3c0062a29f040a", "commit": "fab8989ffba5b051c6e09bb8ab26719e2901f02c", "dispatch": "ses_wf502higheseam05instrua14a0356731a", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r05-fbd2d096/artifact/seam-840a04ab.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r05-fbd2d096/inputs/body-ch12-077d9adc.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r05-fbd2d096/inputs/body-ch34-a0cc79be.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r05-fbd2d096/inputs/body-ch5-6d72a1c3.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r05-fbd2d096/inputs/body-ch6-6bae3486.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r05-fbd2d096/inputs/ch7-55c1891b.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/02-higher-half-kernel/seam/r05-fbd2d096/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r05", "rules": "bd09d2a4b7ff84ca", "unit": "seam", "upstream": {"body-ch12": "077d9adce7c1aba6efb168d022d9a9c9fc51005a1c43b6c22dffb94e59a5eefb", "body-ch34": "bb1cec5552e09850362f6e7e254351fa177323c51067f0db9f2d230cf49f201e", "body-ch5": "6d72a1c3d6621d2070f3eba5fcfa9dda793d6049909503accd2e32930fe82d5a", "body-ch6": "7cfa8669b67fb593b905fd549f75fbb2a36ad49643f6aaec05a45cf65d91c98e", "ch7": "55c1891b990a0ae6d9c8a7eb8dd64f04fc064c4973d0072ef9ce910b606f7a9f"}} -->
## Findings
- [P2] §5 — §5.4 顶部 J1–J4 入口映射表只列 M1/M5/M6、M2/M4/M10/M12、M14/M9、M8/M13，漏掉 M3（§2.4 明说 head.S 成对换栈跳转就是 J4 落点）、M7（§2.2 明说 LOADADDR 对账是 J1 装载侧落点）与 M11（§4.4/§4.5 的 kmain 入口交接），14 条机制里 3 条无归属，§5.0 的 J4 行也只写 M8/M13 — 最小修法：J4 行补 M3、M11，J1 行补 M7（§5.0 的 J4 行同步），或单列未归入 J1–J4 的机制 — 依据: §5.0, §5.4, §1.2, §2.2, §2.4
- [P3] §7.5 — pagetable.c 行写「页表结构与接口见 07 篇」，而 §7.1 的「07 篇」指 07-cross-space-init.md（Direct Map），页表结构实为 02-stage-vm/07-pagetable-struct.md（§7.2 用「07 篇页表结构」并给出链接），同表 establish_boot_dm 行又把 07 篇用于 Direct Map — 最小修法：该行改为带路径的 ../02-stage-vm/07-pagetable-struct.md（或「07 篇页表结构」） — 依据: §7.1, §7.2, §7.5
- [P3] §4.3 — 说「下面的代码是直核面的 build_bootstrap_root_and_enable」，但 §4.5（含 4.5.1 小节）明确跨镜像路径下 boot-shim 也调用同一个 build_bootstrap_root_and_enable（v1 接收面只是不调用它），「直核面的」会把共享函数误写成直核专属 — 最小修法：改为「下面是直核面调用的 build_bootstrap_root_and_enable（跨镜像路径下 boot-shim 在发送侧也调用一次，见 §4.5）；v1 接收面不调用它，只做 resume_additive 的追加」 — 依据: §4.3, §4.5
- [P3] §3.2 — 用「树内自引导路径（boot monitor）」解释走 LOADADDR(p_vaddr) 的 C 侧装载器，但 §2.2 只称 loadfile_elf32.c／树内自引导路径，全文未定义「boot monitor」，读者无法把它对回 §2.2 — 最小修法：改写为「树内自引导路径（loadfile_elf32.c，见 §2.2）」 — 依据: §2.2, §3.2
- [P3] §4.0 — 说「本章按两条入口的真实控制流分节展开实现落点与阶段分工」，但 §4.1–§4.4 是按四个时刻的机制分节（链接脚本、ELF 装载、建根、成对跳转），两条入口的完整控制流只在 §4.5 出现 — 最小修法：改为「本章先分节展开四个时刻的实现落点，再在 §4.5 按两条入口串成完整路径（阶段顺序总表见 §4.6）」 — 依据: §4.0, §4.5
- [P3] §3.0 — 问题入口把 J2 的落点只写成 §3.3/§3.5，漏掉 §3.4（HUGE_PAGE_SIZE/HUGE_PAGE_SIZES/回退档等大页能力正是 J2「粒度」的接口，§3.5 的阶梯选择依赖它） — 最小修法：改为「J2 落 §3.3/§3.4/§3.5」 — 依据: §3.0, §3.4, §3.5
- [P3] §3.6 — 把「恒等映射只覆盖可用内存、不映射 loader 代码与栈，切换后的第一条指令或第一次压栈同样 fault」的例子指向 §4.3，但 §4.3 只给出「恒等窗口覆盖 loader 代码与栈所在页」的约束与缺调用者栈窗口的静默停机，未展开 loader 代码未映射导致第一条取指 fault 的例子 — 最小修法：在 §4.3「两处实现约束」处补一句该后果，或把 §3.6 的指向改到实际落点 — 依据: §3.6, §4.3

## Verdicts
- §1 OK — 对照: §1, §1.1, §1.2, §1.3, §1.4, §2, §3, §4, §5, §6, §7, ch7:§7
- §2 OK — 对照: §2.0, §2.1, §2.2, §2.3, §2.4, §2.5, §2.7, §2.8, §3.1, §5.2, body-ch12:§2
- §3 OK — 对照: §3.0, §3.1, §3.2, §3.3, §3.4, §3.5, §3.6, §3.7, §3.8, §4.3, body-ch34:§3
- §4 OK — 对照: §4.0, §4.1, §4.2, §4.3, §4.4, §4.5, §4.6, §3.1, §3.7, §5.3, body-ch34:§4
- §5 OPEN — 依据: §5.0, §5.4, §1.2, §2.2, §2.4
- §6 OK — 对照: §6.0, §6.1, §6.2, §4.3, §4.4, §5.3, body-ch6:§6
- §7 OK — 对照: §7.1, §7.2, §7.3, §7.4, §7.5, §3.6, §4.5, ch7:§7

## Probes
- 未落地前置: §3.4 已使用「Step 1 的恒等窗口」，Step 编号表到 §3.6 才给出（§3.1 只转指 §3.6/§4.3）。
- 未读懂处: §5.4 顶部映射表未说明 M3、M7、M11 为何不属于任何不变量行。
- 可删句: §4.5 的 4.5.1 小节末「x86 的完整 stub 就是上面这一段」与前句重复，可删。
- 回读: §1→§2→§3→§4→§5→§6→§7 章末与章首承接逐处回读，除 Findings 所列未见新的断链。
- 结构判定: 三架构对照段均点明「实现各异、语义同一」（§2.7、§3.8/§4.4、§5.3、§6.2）。

SUBAGENT WORK END
