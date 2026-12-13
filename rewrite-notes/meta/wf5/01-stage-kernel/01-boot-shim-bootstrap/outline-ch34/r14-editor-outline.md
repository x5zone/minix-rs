<!-- wf5 {"body_sha": "3361d82fda8c4b0b9ea262478243f7f3c3561cc3dd28b72f3099b1a2c799299b", "commit": "cc3e90ecfba7d8e9a7c2619fe070cac014f15931", "dispatch": "ses_wf501bootoutline14editora2d5fc5f54c7", "reads": {"prompt/briefs/editor-outline.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r14-67d48288/editor-outline.prompt.md": 1.0}, "role": "editor-outline", "round": "r14", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §4.4 — 「学会什么」要求区分 wire 解码落 `.bss` 与直核 `BootReport` 深拷贝两条路径，但代码锚点只有 `BootReport`/`store_boot_report`/`decode_envelope`/`BootHandoffV1`/`KernelInfo`，缺跨镜像落盘入口与公共深拷贝，读者核不到「落 `.bss`」这一半。 — 最小修法：在代码锚点补 `os/kernel/src/lib.rs:store_kernel_info` 与 `os/kernel/src/lib.rs:land_and_store`。 — 依据: §4.4, §Ch4 大纲（实现）
- [P2] §4.3A — 失败覆盖表第一行只写四个几何条件的「放行侧」，而设计 Ch4 衔接声明还要求「halt 侧」由 fail-closed 分支与代码审阅兜底，表里没有对应行，读者会以为这四个条件的 halt 臂无覆盖。 — 最小修法：把该行改成「放行侧：QEMU 固定放置稳定执行；halt 侧：fail-closed 分支 + 代码审阅」，或补一行 halt 覆盖。 — 依据: §4.3A, code:§Ch4. 衔接声明
- [P3] §4.1 — 代码锚点里 `os/kernel/src/lib.rs:store_kernel_info` 出现两次，且 `land_and_store` 在「讲什么」「学会什么」里都没有对应句。 — 最小修法：删掉重复的 `store_kernel_info`；`land_and_store` 要么写进接收链，要么从本节锚点移除（§4.4/§4.5 已锚）。 — 依据: §4.1, §4.4
- [P3] §4.6 — 「直核辅助面的 DTB 几何与失败覆盖见 §4.3A」一行挂在「教学要点」之后，落在五字段之外，读者会把它当作与本节并列的残句。 — 最小修法：把这句并进「教学要点」或「讲什么」。 — 依据: §4.6, §4.3A
- [P3] §3.3 — 「学会什么」要求回答「伪造 2 为什么会整包拒绝」，但代码锚点没有 `BadRamAuthority` 或对应解码函数，读者只能从正文猜落点。 — 最小修法：在代码锚点补 `os/libs/minix-boot/src/handoff_v1_read.rs:BadRamAuthority`。 — 依据: §3.3, code:§Ch2. 四条不变量
- [P3] §4.3 — 节名是「取件函数与两种来源」，但「讲什么」还写了 `load_segments_into_*` 的生产/测试分界与越界夹具，而「学会什么」只考取件与复制边界，节名与学习目标都没有接住这段。 — 最小修法：节名改为「取件与装载：两种来源」，或在「学会什么」补一条生产/测试段装载入口的判据。 — 依据: §4.3, §4.2

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — 依据: §本质 / 大纲原则, §构件声明, code:§Ch3. 决策清单, fact:fact#F5
- §本质 / 大纲原则 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, code:§Ch1. 核心抽象
- §构件声明 OK — 依据: §Ch3 大纲（设计决策）, §Ch4 大纲（实现）
- §Ch3 大纲（设计决策） OK — 依据: code:§Ch3. 决策清单, fact:fact#F5
- §3.1 OK — 依据: fact:fact#F4, fact:fact#F1, code:§Ch1. 核心抽象
- §3.2 OK — 依据: code:§Ch3. 决策清单, fact:fact#F1, fact:fact#F5
- §3.3 OK — 依据: code:§Ch2. 四条不变量, code:§Ch1. 核心抽象, fact:fact#F5
- §3.4 OK — 依据: code:§Ch3. 决策清单, code:§Ch1. 核心抽象
- §3.5 OK — 依据: code:§Ch3. 决策清单, code:§Ch1. 核心抽象
- §3.6 OK — 依据: code:§Ch3. 决策清单, fact:fact#F3, fact:fact#F4
- §3.7 OK — 依据: code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §3.8 OK — 依据: code:§Ch2. 四条不变量, code:§Ch3. 决策清单
- §Ch4 大纲（实现） OK — 依据: code:§Ch4. 衔接声明, fact:fact#F3
- §4.1 RESOLVED — F-9dbfe304830f — "能按 argv 解析 → 自建 MNXBOOT1 表 → 装 DTB 指针/文件表地址 → fail-closed 的顺序说明 U-Boot shim 准备段。"
- §4.2 OK — 依据: code:§Ch4. 衔接声明, §Ch4 大纲（实现）
- §4.3 OK — 依据: code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 OPEN — 依据: §4.3A, code:§Ch4. 衔接声明
- §4.4 OPEN — 依据: §4.4, §Ch4 大纲（实现）
- §4.5 OK — 依据: §Ch4 大纲（实现）, code:§Ch1. 核心抽象
- §4.6 OK — 依据: §3.4, code:§Ch3. 决策清单
- §4.7 OK — 依据: code:§Ch4. 衔接声明, fact:fact#F1, fact:fact#F2, fact:fact#F3
- §4.8 OK — 依据: code:§Ch4. 衔接声明, §4.9
- §4.9 OK — 依据: code:§Ch4. 衔接声明, §4.7, §4.8
- §审查 OK — 依据: §01-boot-shim-bootstrap — Ch3&&Ch4 大纲, §本质 / 大纲原则

## Probes
- 结构冗余: §4.9 的 02/03 归属清单与 §4.7 的 C 对照有重叠（cstart 归 03、页表归 02）；两节分工仍成立（§4.7 对接收点，§4.9 给章级边界），但清单需同源以免漂移。
- 最强结构风险: §4.1 同时承担入口链、接收链、分类澄清与 U-Boot 准备段，读者负荷全章最高；仍成立因为它只是导航节，§4.2–§4.3A 随后各只展开一段链。
- 回读: §3.7 的门链顺序要与 §3.8 的四类反例对读，正文若只给文字顺序，读者需要回读一次。
- 锚点复核: §4.1 的 install_dtb_ptr/install_boot_file_table 现指 opensbi_helpers.rs，与修复 diff 一致。

SUBAGENT WORK END
