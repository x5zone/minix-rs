<!-- wf5 {"body_sha": "bd3577ffc73b3bfe5110da00ffa1d1b8f398834500a69c203892bbdea3766409", "commit": "863d675309f6ac903c4bdd462f5ba2cc94a40d00", "dispatch": "ses_wf501bootbodych112editor1cc0e0988459", "reads": {"prompt/briefs/editor.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch12.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r12-8946a14c/artifact/body-ch12-db703bfd.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch12/r12-8946a14c/editor.prompt.md": 1.0}, "role": "editor", "round": "r12", "rules": "cfea16e1578182cf", "unit": "body-ch12", "upstream": {"fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch12": "6fa7e4e3b9cd75ada71fa0f6c7ecf81bb2fc5a522c9f582b7ce655dc41c8615e"}} -->
## Findings
- [P3] §1.1 — `kinfo_t` 字段说明里「（即 boot 进程镜像表）（`kmain` 随后用内核自带的 `image[]` 覆盖全局 `kinfo.boot_procs`）」两个括注相邻，后一括注又与本节后面讲 `image[]` 的段落重复，读起来打结 — 最小修法：合并为「（即 boot 进程镜像表，`kmain` 随后用内核自带的 `image[]` 覆盖全局 `kinfo.boot_procs`）」，或删去后一括注 — 依据: outline-ch12:§1.1
- [P3] §1.2 — I3 段称「`cstart` 是接收之后的第一段 C 初始化」，但 ARM 的 `kmain` 在 `cstart()` 前还调用 `arch_ser_init()`，措辞过强 — 最小修法：改为「`cstart` 是接收之后的主要 C 初始化」，或删去「第一段」 — 依据: fact:fact#F2
可删句: §1.1 — 「三个对象的产生者与窗口差异已在上文逐项说明，这里只留一条线索：复制先于使用（§1.2 的 I1），字段级对应见 §2.2。」只是承上启下的过渡，删去不影响本节内容。

## Verdicts
- §1.0 OK — 对照 outline-ch12:§1.0、fact:fact#F1
- §1.1 OK — 对照 outline-ch12:§1.1、fact:fact#F1
- §1.2 OK — 对照 outline-ch12:§1.2、fact:fact#F2
- §1.3 OK — 对照 outline-ch12:§1.3、fact:fact#F1、fact:fact#F2
- §1.4 OK — 对照 outline-ch12:§1.4、fact:fact#F1
- §2 OK — 对照 outline-ch12:§2.0、fact:fact#F1
- §2.0 OK — 对照 outline-ch12:§2.0、fact:fact#F1
- §2.1 OK — 对照 outline-ch12:§2.1、fact:fact#F2
- §2.2 OK — 对照 outline-ch12:§2.2、fact:fact#F5
- §2.3 OK — 对照 outline-ch12:§2.3、fact:fact#F2
- §1 RESOLVED — F-fa01770f8702 — "内核自带的进程镜像表 `image[]` 在 `kmain` 中覆盖 `kinfo.boot_procs`"

## Probes
- 结构判定: Ch1 按本质建模组织（三个接收对象、四条不变量、三路径对照），Ch2 用必要 C 节选逐条落码；两章小结与章末掌握物齐备，符合本章角色。
- 构件判定: 大纲声明 Ch1/Ch2「失败对照」为无；正文只有不变量表的「破坏形态」列与 §2.0 的失败形态段，未另立失败对照构件，符合声明。
- 三架构判定: §1.3 明写「实现各异」「语义同一」，riscv64 行标注示意，未把三条路径说成全部构造路径。
- 术语判定: 未命中禁用词表；「三件套」「暂存/最终全局」「构造侧/发送侧」均在首次出现处有说明或用 § 指路。
- 回读: §2.1 的 ARM 失败边界一段括注较密，但主线仍是「缺省来源在构造侧」，读者可跳过括注继续。
- 取证腔: 「唯一来源是」「便于逐条对账」等措辞偏核对口吻，属技术说明，未构成过程痕迹。
- 读者操作指令: §1.4 的「先遮住答案栏自答」是自检表用法说明，不影响正文叙述。
- 重复: 「路径身份与数量归 Ch3」在 §1.3、§1.4 与小结各出现一次，作为范围护栏，未逐段重复。

SUBAGENT WORK END
