<!-- wf5 {"body_sha": "ee0b74ff1bb793418946dfd64328fdaf3311062ed3a925ea0d0469b7b7c74b57", "commit": "7983aa0c94971fcb37e2ea40d80f9c6f8744c1c9", "dispatch": "ses_wf501bootcode39designe4e2bd68f180", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r39-fd72351b/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r39-fd72351b/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r39", "rules": "7b2b2c4b62d88b8b", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch3. 决策清单 — P-8 的 BOARD 生成面：`normalize_param_buf` 带 `board: Option<&str>` 参数与整段 `if let Some(board)` 生成逻辑，但全部生产调用点（bootface_common、uefi_helpers、opensbi_helpers）都传 `None`，仓库内也没有 BOARD 键的读者，属于只在测试里活的提前扩展点；删掉参数与分支后生产输出逐字节不变（本来就不写 BOARD），外部 `BOARD` 记录仍照旧被保留键规则拒绝，将来某个 leg 真有板名来源时再随第一个调用者加回，语义覆盖不减 — 最小修法：签名改为 `normalize_param_buf(input: &[u8], out: &mut [u8]) -> ParamStats`，删 `BOARD_RECORD_MAX` 与生成块，三处调用点去掉 `None`，board 相关测试随之删除或并入 ARCH 测试 — 依据: §Ch3. 决策清单, fact:fact#F1
- [P2] §Ch2. 四条不变量 — `KernelInfo::validate_view` 对 memmap 与 reserved_regions 各写一遍「span 溢出 / 零长度 / 基址页对齐 / 长度页对齐」四连检查（kernel_info.rs 的两段相邻循环），而同一函数的排序与两表相交检查已用 `[("memmap", …), ("reserved_regions", …)]` 的单循环；两份循环除表名外逐字相同，合并后断言集合与 panic 文案（用 `{list_name}[{i}]`）逐字保留，语义覆盖不减 — 最小修法：把两段循环并成 `for (list_name, list) in [("memmap", view.memmap), ("reserved_regions", view.reserved_regions)] { for (i, r) in list.iter().enumerate() { … } }`，消息前缀统一由 `list_name` 拼出 — 依据: §Ch2. 四条不变量, §Ch1. 核心抽象
- 删法: §Ch3. 决策清单 / os/libs/minix-boot/src/boot_params.rs:normalize_param_buf 与 §Ch2. 四条不变量 / os/libs/minix-boot/src/kernel_info.rs:validate_view 两处整块可删：BOARD 生成分支无生产调用者、两份逐表对齐循环可并成一份，删后语义覆盖不减。

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — 对照 §Ch1、§Ch2、§Ch3、§Ch4 与 fact:fact#F1、fact:fact#F2、fact:fact#F5、body-ch12:§1.1–§1.3：状态/轴/前序声明与八条决策的落点在代码集里逐条成立。
- §Ch1. 核心抽象 OK — 对照 §01-design.v4 与 fact:fact#F1、body-ch12:§1.1：三份交接数据加一条衔接、KernelInfo/BootReport/BootHandoffV1 的分工、entry_point 不属载荷，均与 minix3/minix/kernel/main.c、pre_init.c 及 os/ 代码一致。
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量, §Ch1. 核心抽象（validate_view 的 memmap/reserved 两份逐表对齐检查重复）
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, fact:fact#F1（P-8 的 BOARD 生成分支无生产调用者）
- §Ch4. 衔接声明 OK — 对照 §01-design.v4、fact:fact#F3、body-ch12:§1.3：01/02 分工、UEFI 的 EBS→配置 DTB 交叉校验→bootstrap 边界校验→enter_kernel_image_v1 顺序、U-Boot shim 的投影前来源审计，以及 pre_init/head.S 切分，均在代码与 C 源里成立。

## Probes
- CE-01: PASS — evidence: 表：failures=[], freeze_failures=[]（引擎开轮前已跑；表未单列 CE-01 行，按无失败项处理）
- 结构判定: 5 个位置逐条判过：§Ch2、§Ch3 各一条 P2，§01-design.v4/§Ch1/§Ch4 无 P0–P3 发现。
- 减法棘轮: 本轮材料里没有 ## SUBTRACTION-TABLE 可对账，故只报可删项、不判 FAIL；FileLoader 有两个真实实现加测试替身，`_padding` 是字节拷贝载荷的显式填充（删掉会读未初始化填充），均判保留。

SUBAGENT WORK END
