<!-- wf5 {"body_sha": "58ce67f9336fd51ce9189a0af3ed186c34cfcbdf825a20e5abbd34af901c0fcb", "commit": "9ef6d0b8ac0c6869ab09d26fc73221c9c653fb40", "dispatch": "ses_wf501bootbodych303instru7551154a21c7", "reads": {"prompt/briefs/instructional.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/doc-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r03-28f22831/artifact/body-ch34-1af0718e.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/body-ch34/r03-28f22831/instructional.prompt.md": 1.0}, "role": "instructional", "round": "r03", "rules": "cfea16e1578182cf", "unit": "body-ch34", "upstream": {"code": "02fe750abff022359b9ebe54ab2fa871c62d9f9cbf907bb8ca6cf515a33d188b", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb", "outline-ch34": "f2c5e59355e2028cf9c5e32399b2f831ca1e497db7e0642d340ebcb15a138c2c"}} -->
## Findings
- [P3] §3.2 — 字段计数链「16 → 13 → 14 → 10」的起点 16 没有来源说明，读者无法核对第一跳。 — 补 16 的版本出处，或删去起点只留 13 → 14 → 10。 — 依据: outline-ch34:§3.2
- [P1] §3.3 — 三架构段只落了 /memory 页对齐一条 [ARCH]，漏掉大纲与设计都点名的「C 两个 32 位端口把可用内存截在 4 GiB、Rust 三架构保留 4 GiB 以上」。 — 在现有 [ARCH] 后补同标签的第二条差异，并保留语义同一的收句。 — 依据: outline-ch34:§3.3, code:§Ch1. 核心抽象
- [P2] §3.3 — 覆盖审计缺取整口径：声明保留向外取整到整页、固件前缀经 push_span 内向取整，正文只说「逐字节可解释」。 — 审计段补一句取整规则，并与 /memory 的 rounddown 区分。 — 依据: outline-ch34:§3.3, code:§Ch2. 四条不变量
- [P1] §3.5 — FileBytes 未回答「为什么不用 Cow」：to_mut/make_mut/From 会把 U-Boot 借用静默变成堆拷贝。 — 变体表后补一句 Cow 否决理由与「FileBytes 无变异 API」。 — 依据: outline-ch34:§3.5, code:§Ch3. 决策清单
- [P2] §3.6 — 大纲要求本节只给分组与路径名，正文却重列发送侧落点并展开 enter_kernel_image_v1、U-Boot shim 链与 medany，与 §4.1/§4.6 重复。 — 压回五路径表与三架构矩阵，入口与跳转细节回指 §4.1/§4.6。 — 依据: outline-ch34:§3.6, outline-ch34:§4.1
- [P1] §4.1 — 大纲的学会什么要求复述 U-Boot 准备段五步，正文只有 uboot_main → prepare_boot；parse_hex_arg/install_dtb_ptr/build_shim_table/install_boot_file_table 全缺。 — 入口表后补五步序列与「U-Boot 只 stage 文件、预置表 phys_addr 可能陈旧」的自建表理由。 — 依据: outline-ch34:§4.1
- [P1] §4.3 — 大纲 §4.3A 的直核准备段与失败覆盖表全缺：DTB 几何门、fdt_table_pa/select_boot_table/table_magic_ok、bump_alloc_pages、place_modules 顺序都不可见。 — 恢复 §4.3A（或并入 §4.3）：几何 → 摆件 → 填表 → 发布顺序加覆盖表。 — 依据: outline-ch34:§4.3A
- [P2] §4.3 — 生产/测试装载分界未讲：load_segments_into_buffer 只在测试编译、生产走 load_segments_into_phys_memory，越界与低于 buf_base 的夹具也没落点。 — 装载段补两句入口与夹具。 — 依据: outline-ch34:§4.3, code:§Ch3. 决策清单
- [P2] §4.3 — 两种 FileLoader 实现的差异表与 U-Boot 表构建段在 §3.5.1 已讲，大纲要求差异表只在 §3.5、不重列。 — 压缩为一句回指 §3.5.1，只保留 load_kernel_with_loader_gated 与防线 A–D。 — 依据: outline-ch34:§4.3, outline-ch34:§3.5

## Verdicts
- §3 OK — outline-ch34:§Ch3 大纲（设计决策）, code:§Ch3. 决策清单
- §3.1 OK — outline-ch34:§3.1, fact:fact#F4
- §3.2 OK — outline-ch34:§3.2, code:§Ch3. 决策清单
- §3.3 OPEN — 依据: outline-ch34:§3.3, code:§Ch1. 核心抽象
- §3.4 OK — outline-ch34:§3.4, code:§Ch3. 决策清单
- §3.5 OPEN — 依据: outline-ch34:§3.5, code:§Ch3. 决策清单
- §3.6 OPEN — 依据: outline-ch34:§3.6, outline-ch34:§4.1
- §3.7 OK — outline-ch34:§3.7, code:§Ch2. 四条不变量
- §3.8 OK — outline-ch34:§3.8, code:§Ch3. 决策清单
- §4 OK — outline-ch34:§Ch4 大纲（实现）, code:§Ch4. 衔接声明
- §4.1 OPEN — 依据: outline-ch34:§4.1
- §4.2 OK — outline-ch34:§4.2
- §4.3 OPEN — 依据: outline-ch34:§4.3A, outline-ch34:§4.3
- §4.4 OK — outline-ch34:§4.4
- §4.5 OK — outline-ch34:§4.5
- §4.6 OK — outline-ch34:§4.6
- §4.7 OK — outline-ch34:§4.7, fact:fact#F1
- §4.8 OK — outline-ch34:§4.8
- §4.9 OK — outline-ch34:§4.9

## Probes
- 未落地前置: §3.4.1（VMA/LMA）首次出现在判据结论，前文只以「执行地址/装载地址」描述，没有把两个缩写交给读者。
- 结构判定: §3.6 与 §4.1、§4.3 与 §3.5.1 各有一处重复；§3.4.3 与 §4.1 的三架构段已说共同语义，但未用「实现各异、语义同一」的定式。

SUBAGENT WORK END
