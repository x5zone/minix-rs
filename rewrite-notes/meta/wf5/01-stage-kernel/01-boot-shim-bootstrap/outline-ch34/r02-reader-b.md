<!-- wf5 {"body_sha": "040b59dadcbf23cf26a4b141e70d78c9ee8785cc814137e236d59fe3c57ea916", "commit": "7bf30d2cd56eff3e2ca6b5cf4d99ea9df3dd98d9", "dispatch": "ses_wf501bootoutline02reader93f732d9c4d7", "reads": {"prompt/briefs/reader-b.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/outline-review.md": 1.0, "prompt/review-rules/style.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "rewrite-notes/meta/outline/01-stage-kernel/01-boot-shim-bootstrap-ch34.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/outline-ch34/r02-5c67ec04/reader-b.prompt.md": 1.0}, "role": "reader-b", "round": "r02", "rules": "cfea16e1578182cf", "unit": "outline-ch34", "upstream": {"code": "601c4a3bc94323beae1d5763c532457b75efb85195bd311433c0c4ad535ee128", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §3.1 — “i386 C 启动路径仍是 Multiboot（earm 走 bootargs）”是 C 侧事实断言，但本节代码锚点只有 Rust 的 `BootHandoffV1`/`BootReport`；C 锚点到 §4.7 才出现，读者在 §3.1 无从核对这条边界。 — 在 §3.1 代码锚点补 `minix3/minix/kernel/arch/i386/head.S`（Multiboot 入口）与 `minix3/minix/kernel/arch/earm/pre_init.c:get_parameters`（bootargs），或把 C 边界挪到 §4.7。 — 依据: fact:fact#F4, fact:fact#F2
- 盲重建分歧: 无（检验依赖边 §3.6 → §4.1 与 §3.4 → §4.6；由本质重建的“设计决策 → 实现”节序与实际一致）

## Verdicts
- §01-boot-shim-bootstrap — Ch3&&Ch4 大纲 RESOLVED — F-9a4252584471 — "设计编号口径：D-I1–D-I4、P-1–P-8（含 P-6-A/P-6-B）"
- §本质 / 大纲原则 RESOLVED — F-60560fcc4199 — "跨镜像通路先收敛成固定宽度的 `BootHandoffV1` wire，直核通路先收敛成借用视图"
- §本质 / 大纲原则 RESOLVED — F-c7b8abe8d500 — "本大纲的 D-I1–D-I4 是设计侧交接不变量"
- §构件声明 RESOLVED — F-bee34e9f0b02 — "arena：跨镜像通路一次性交接区"
- §构件声明 RESOLVED — F-fb633769600d — "P-1–P-8（含 P-6-A/P-6-B）的决策与失败对照"
- §Ch3 大纲（设计决策） OK — 依据: code:§Ch3. 决策清单, §本质 / 大纲原则
- §3.1 RESOLVED — F-848d0a112d9e — "收敛成跨镜像通路的 `BootHandoffV1` wire 或直核通路的 `BootReport<'_>`"
- §3.1 OPEN — 依据: fact:fact#F4, fact:fact#F2
- §3.2 RESOLVED — F-6bfaf99f252d — "`minix3/minix/include/minix/param.h:kinfo_t`"
- §3.2 RESOLVED — F-d47d548e6846 — "与一个 4 B `_padding` 尾部对齐填充（保证零值，共 32 B；`user_sp` 固定为 `USER_STACK_TOP`）"
- §3.3 RESOLVED — F-05122d8e52f9 — "混合来源通路按声明的 `RamAuthority` 用 `audit_source_coverage_for` 过滤"
- §3.3 RESOLVED — F-76f0e82036e0 — "`reg` 字节长度不是地址/长度单元宽度的整数倍时在投影前拒绝"
- §3.4 RESOLVED — F-75f964080fdf — "这按 D-I3 说明所有权：wire 标量让接收侧续接"
- §3.5 OK — 依据: code:§Ch3. 决策清单, §4.3
- §3.6 RESOLVED — F-0c33bf1f2364 — "U-Boot shim 通路没有 EBS"
- §3.6 RESOLVED — F-829eb2b0e7ed — "`os/boot-shim/src/uefi_helpers.rs:prepare_and_enter_kernel_image`（UEFI 入口）"
- §3.7 OK — 依据: code:§Ch2. 四条不变量, §3.8
- §3.8 OK — 依据: code:§Ch2. 四条不变量, §3.7
- §Ch4 大纲（实现） OK — 依据: code:§Ch4. 衔接声明, §3.7
- §4.1 RESOLVED — F-497063055a5f — "先给链，再按通路分组"
- §4.1 RESOLVED — F-eca3b4eb1ea3 — "沿用 §3.6 的“文件通路/直核通路”分类（§3.5 只定义 `FileLoader` 取件抽象）"
- §4.2 OK — 依据: code:§Ch4. 衔接声明, §3.6
- §4.3 RESOLVED — F-47247cd17cdb — "`load_kernel_with_loader_gated` 如何把“取件”与“装载段”解耦"
- §4.4 RESOLVED — F-271338eb083d — "跨镜像通路经 wire 解码"
- §4.5 RESOLVED — F-5937a3396ab1 — "`os/kernel/src/globals.rs`（六个 landing store 与容量）"
- §4.6 OK — 依据: code:§Ch3. 决策清单, §3.4
- §4.7 RESOLVED — F-84ff804cf89e — "设计 Ch4 的衔接还写明"
- §4.8 OK — 依据: code:§Ch4. 衔接声明, §4.7
- §4.9 RESOLVED — F-4d51236b538d — "跨镜像通路的落盘终点；直核通路对应 `store_boot_report`"
- §审查 RESOLVED — F-6a58803de82a — "§3.2 已锚 C `kinfo_t`，§4.3 锚实际符号，§4.5 锚 `globals.rs` 六个 store"

## Probes
- 结构判定: Ch3 设计决策先于 Ch4 实现，依赖边 §3.6 → §4.1 与 §3.4 → §4.6 均成立
- 最强结构风险: §3.7 → §3.8 的前向引用（门链先讲、失败形态后讲）；仍成立，因为门链判据自足，§3.8 只做对位
- 大纲读者问句: 在 §3.4 读换手时还没读到 §4.6 的 BUMP_NEXT 布局；设计先于实现，属正常顺序，不算依赖倒置
- 未读懂处: §4.8 单列 DM 概念入口，但 establish_boot_dm 的调用点在 §4.1/§4.6 的 resume 链中没有出现
- 越界: 无越界；§4.8 只给 02 的概念入口，§4.9 只列归属，不展开机制

SUBAGENT WORK END
