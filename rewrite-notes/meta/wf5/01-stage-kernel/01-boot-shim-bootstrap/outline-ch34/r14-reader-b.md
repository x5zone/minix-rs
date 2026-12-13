<!-- wf5 {"body_sha": "4efa32c714d2b6086cd4bde4ade72b7f53e0ed3889bc7f566c955db5a75bcf5d", "commit": "cc3e90ecfba7d8e9a7c2619fe070cac014f15931", "dispatch": "ses_wf501bootoutline14reader9869bafa201d", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r14-67d48288/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r14", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §4.1 — 「讲什么」与「学会什么」把 U-Boot shim 准备段写成 argv 解析 → 自建 MNXBOOT1 表 → 装 DTB 指针/文件表地址，但 `uboot_main` 的实际顺序是 `parse_hex_arg` → `install_dtb_ptr` → `build_shim_table` → `install_boot_file_table`，读者会学到错误的执行顺序 — 最小修法：改成「`parse_hex_arg` → `install_dtb_ptr` → `build_shim_table` → `install_boot_file_table`」，或删去顺序承诺只列步骤名 — 依据: code:§Ch4. 衔接声明, fact:fact#F4
- [P3] §4.1 — 代码锚点里 `os/kernel/src/lib.rs:store_kernel_info` 连续出现两次（`store_boot_report`、`store_kernel_info`、`land_and_store`、`store_kernel_info`、`arch_boot_resume_v1`），是上一轮修复追加锚点时留下的重复项 — 最小修法：删掉重复的一个。

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明, fact:fact#F3
- §本质 / 大纲原则 OK — code:§Ch1. 核心抽象, code:§Ch2. 四条不变量
- §构件声明 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §Ch3 大纲（设计决策） OK — code:§Ch3. 决策清单, fact:fact#F5
- §3.1 OK — fact:fact#F4, code:§Ch1. 核心抽象
- §3.2 OK — code:§Ch3. 决策清单, fact:fact#F1
- §3.3 RESOLVED — F-3933b53ab63b — "authority 的取值在发送侧确定：UEFI 面构造 `RamAuthority::UEFI`，直核辅助面构造 `RamAuthority::DTB`"
- §3.4 OK — code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §3.5 OK — code:§Ch3. 决策清单
- §3.6 OK — fact:fact#F3, code:§Ch3. 决策清单
- §3.7 OK — code:§Ch2. 四条不变量, code:§Ch4. 衔接声明
- §3.8 OK — code:§Ch2. 四条不变量, fact:fact#F2
- §Ch4 大纲（实现） OK — code:§Ch4. 衔接声明
- §4.1 RESOLVED — F-180a1f7da2e5 — "直核辅助面 `arch_boot_finish` → `store_boot_report` → `arch_boot_impl` → `establish_boot_dm` → `jump_to_kmain`"
- §4.1 OPEN — 依据: code:§Ch4. 衔接声明, fact:fact#F4
- §4.2 OK — code:§Ch4. 衔接声明
- §4.3 RESOLVED — F-8c5daa441851 — "生产/测试分界：`load_segments_into_buffer` 只在测试里编译，生产用 `load_segments_into_phys_memory`"
- §4.3A 直核辅助面：DTB 几何、模块摆放与失败覆盖 RESOLVED — F-24e53cbb0490 — "| DTB magic bad | halt | 宿主 `dtb_magic_is_pinned` 钉住谓词；QEMU 先拒绝，内核臂不可达 |"
- §4.4 RESOLVED — F-5fe2e5afcb6c — "直核通路把栈上 `BootStorage` 的 `BootReport` 交给 `store_boot_report`；跨镜像通路把 wire 解码（`handoff_v1_read`）成 `KernelInfo` 后交给 `store_kernel_info`"
- §4.5 OK — code:§Ch2. 四条不变量
- §4.6 OK — code:§Ch3. 决策清单, code:§Ch4. 衔接声明
- §4.7 OK — fact:fact#F1, fact:fact#F2, code:§Ch4. 衔接声明
- §4.8 OK — code:§Ch4. 衔接声明
- §4.9 OK — code:§Ch4. 衔接声明, fact:fact#F3
- §审查 OK — code:§Ch3. 决策清单

## Probes
- 盲重建: 由本质与知识点清单重建 Ch3 为「协议边界 → 类型台账 → 内存表/来源 → 换手 → 取件 → 路径分组 → 门链 → 失败对照」，Ch4 为「入口链 → 逐路径 → 接收构造 → 落地区 → arena → C 对照 → DM → 边界」；与实际节序一致。
- 盲重建分歧: 无；实际检验的依赖边为 §3.3 → §3.7（authority 取值先于门链使用）与 §4.4 → §4.5（接收构造先点名落地区，§4.5 再展开）。
- 结构判定: 节序成立；§4.1 对 §4.6/§4.8 的指路与 §4.4 对 §4.5 的指路都是显式前瞻，不构成依赖倒置。
- 读者问句: 逐节走查 §3.1–§3.8 与 §4.1–§4.9，未发现「读到这里却还没给」的概念。
- 越界: 无；Ch3 只谈设计决策与 §3.8 失败对照，Ch4 的 §4.7–§4.9 把 cstart、页表与 DM 机制显式划给 02/03。
- 回读: §4.1 的 U-Boot 准备段顺序已对照 `uboot_main` 重读，见 [P2]。

SUBAGENT WORK END
