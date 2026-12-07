<!-- wf5 {"body_sha": "449da816c7c9e3edf9da3203915e733aef1baefbb60c7bf9b1d33f8a6dd41b61", "commit": "702d82d4ba8a6306f055f493564254e68d8d07c9", "dispatch": "ses_wf501bootcode01design686881b8236b", "reads": {"minix3/minix/kernel/arch/i386/pre_init.c": 1.0, "minix3/minix/kernel/main.c": 1.0, "os/boot-shim/src/loader.rs": 1.0, "os/kernel-image/src/bootface_common.rs": 1.0, "os/kernel/src/misc.rs": 1.0, "os/libs/minix-boot/src/boot_params.rs": 1.0, "os/libs/minix-boot/src/boot_storage.rs": 1.0, "os/libs/minix-boot/src/handoff_v1.rs": 1.0, "os/libs/minix-boot/src/kernel_info.rs": 1.0, "os/libs/minix-boot/src/memmap_source.rs": 1.0, "os/libs/minix-types/src/types/kerninfo.rs": 1.0, "os/libs/minix-types/src/types/kinfo.rs": 1.0, "prompt/briefs/design-subtraction.md": 1.0, "prompt/review-rules/L0.md": 1.0, "prompt/review-rules/code-excellence.md": 1.0, "prompt/review-rules/code-review.md": 1.0, "rewrite-notes/meta/design/01-stage-kernel/01-design.v4.md": 1.0, "rewrite-notes/meta/fact/01-stage-kernel/01-boot-shim-bootstrap.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r01-327df71f/design-subtraction.prompt.md": 1.0, "tmp/workflow-v5/runs/01-stage-kernel/01-boot-shim-bootstrap/code/r01-327df71f/inputs/body-ch12-0839851b.md": 1.0}, "role": "design-subtraction", "round": "r01", "rules": "266009b39ee5e73e", "unit": "code", "upstream": {"body-ch12": "0839851b6a7b4139086d1b977f8a2e5b43cb922f9fd4a330e3862b29fa256dcc", "fact": "783e8a5d1bbe2446a622246f3a7c530e67f29b4c699cfb0295e8151f5f4b16eb"}} -->
## Findings
- [P2] §Ch1. 核心抽象 — memmap_source.rs 的私有 DtbArrays 与公开 DtbMapOwned 是同一组 8 个字段的同形结构，collect_owned 只做逐字段改名拷贝，DtbArrays 不承载任何独立不变量 → 让 collect_arrays 直接构造并返回 DtbMapOwned（字段统一为 *_len），删除 DtbArrays。 — 删除 DtbArrays；collect_arrays 返回 DtbMapOwned，collect_owned 变成单行转发或直接并入；语义覆盖不减，因为两者一一对应且都归调用方栈所有。 — 依据: §Ch1. 核心抽象, §Ch2. 四条不变量
- [P2] §Ch1. 核心抽象 — Ch1 第 1 条给 memmap 的「按启动路径保留或标记、消费者各自扣除」偏离标了 [ARCH]，但 kernel_info.rs 的 memmap 字段文档只有文字描述、没有 [ARCH: ...] 标注，三处口径缺代码一处 → 在该字段文档补同口径的 [ARCH: ...]。 — 在 os/libs/minix-boot/src/kernel_info.rs 的 memmap 字段注释加一条与设计同义的 [ARCH: ...]，或在设计里改引该字段并写明代码锚点。 — 依据: §Ch1. 核心抽象, fact:fact#F5
- [P2] §Ch2. 四条不变量 — D-I3 的「每族 fill_* 只接受一次」在 boot_storage.rs:BootStorage 里写成 5 个 *_committed: bool 与 6 个长度字段（内存表一族是 map_committed + memmap_len + reserved_len），提交位与长度可以各自被改坏，是可表示的非法态 → 内存表一族改 Option<MapCounts>，其余四族改 Option<usize>（None 未提交、Some(n) 已提交前缀），fill_* 断言 is_none，report 用 unwrap_or(0)。 — 删除 5 个 bool 与 4 个长度字段，保留 map: Option<MapCounts> 加 modules/platform/param/sources 四个 Option<usize>；语义覆盖不减，因为 Option 表达同一状态集合，去掉的是「长度有值而提交位为假」这一非法组合。 — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- [P2] §Ch3. 决策清单 — misc.rs 的 ProcInfoBuild 与 PrivInfoBuild 各只有一个实现（ProcInfoStruct/PrivInfoStruct）且只被同一文件导入，属于单实现单导入者的扩展 trait → 改成同文件自由函数 proc_info_from_kprocess / priv_info_from_kpriv，调用点由 Type::method(p) 变成 fn(p)，两个 trait 整块删除。 — 删除两个 trait 及其 impl，保留同名自由函数（两个目标类型都在 minix-types，跨 crate 类型不能加固有 impl，所以函数就是直接写法）；语义覆盖不减，因为没有第二个实现、没有跨 crate 导入。 — 依据: §Ch3. 决策清单
- [P2] §Ch3. 决策清单 — load_kernel_with_loader 是 load_kernel_with_loader_gated(loader, |_| {}) 的薄包装且全仓库零调用（UEFI 通路直接 compute_kernel_layout + validate，U-Boot 通路已用 gated 形式）→ 删除该函数，需要无 gate 语义时显式写 gated(loader, |_| {})。 — 删除 os/boot-shim/src/loader.rs:load_kernel_with_loader；语义覆盖不减，因为没有任何调用点失去能力。 — 依据: §Ch3. 决策清单, fact:fact#F3
- [P2] §Ch3. 决策清单 — P-1 的 wire 信封字段 kern_virt_base/kern_phys_base 被包成零方法、零生产使用者的 WireVirtAddr/WirePhysAddr（生产写入与读取都走 envelope_offsets 的裸 u64），两者不封任何非法态，Ch1 也把内核位置写成三个标量 → 字段直接改为 u64，删除两个 newtype 与两行 size 断言。 — 删除 handoff_v1.rs:WireVirtAddr/WirePhysAddr，BootHandoffV1 对应字段改 u64，round-trip 测试改直接构造 u64；语义覆盖不减，因为 repr(transparent) 已保证两者与 u64 同布局同取值。 — 依据: §Ch3. 决策清单, §Ch1. 核心抽象

## Verdicts
- §01-design.v4 — 引导交接载荷（2026-11-21 重写轴） OK — §Ch1. 核心抽象, §Ch2. 四条不变量
- §Ch1. 核心抽象 OPEN — 依据: §Ch1. 核心抽象, fact:fact#F5
- §Ch2. 四条不变量 OPEN — 依据: §Ch2. 四条不变量, §Ch3. 决策清单
- §Ch3. 决策清单 OPEN — 依据: §Ch3. 决策清单, fact:fact#F3
- §Ch4. 接缝声明 OK — §Ch4. 接缝声明, fact:pre

## Probes
- CE-01: PASS — evidence: 表：代码集 10 个 os/**/*.rs，failures 为空（warnings: CE-02、CE-05、CE-06、CE-08）
- 删法: §Ch2 / os/libs/minix-boot/src/memmap_source.rs:DtbArrays → 直接返回 DtbMapOwned，删掉同形结构的整层改名拷贝。
- 减法棘轮: 本轮没有新增抽象提案（只提删除），SUBTRACTION-TABLE 为空是合法零。
- 核对范围: 01-design.v4 五节、fact 01、body-ch12、10 个 os/**/*.rs 与 minix3 的 main.c/pre_init.c 已通读；减法候选按 trait、newtype、间接层、bool 状态、预留变体逐类过，除已报项外未见单实现且单导入者的 trait。

SUBAGENT WORK END
