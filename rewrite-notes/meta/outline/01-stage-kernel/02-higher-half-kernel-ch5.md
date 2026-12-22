# 02-higher-half-kernel — Ch5 大纲

本章大纲按三层证据组织：宿主单测、布局契约 L0–L10、真机门链；每条不变量落到可执行证据并标出边界。

## 本质 / 大纲原则

镜像语义的保证分散在宿主单测、布局契约 L0–L10 与真机串口路标三层；本章把 J1–J4 每条不变量映射到可执行证据，区分「能证明什么」与「不能证明什么」。证据边界与失败现场同样要写明，不能用一条绿门掩盖未证部分。

三架构: Ch5 §5.2 的 L9 布局断言与 §5.3 的三份测试内核都按三架构同判，L10 仅 x86_64；三架构语义同一、表达式因架构而异。

## 构件声明

| Ch | 章首第一句 | 小结 | 术语候选 | 失败对照 |
|---|---|---|---|---|
| Ch5 | 本章从“跑过测试不等于语义正确”出发，追问每条不变量由哪层证据守住。 | 需要 —— 三层证据的分工与已知证据边界是判断镜像语义是否成立的总纲。 | 宿主单测：证明解析、装载仿真与建表在无硬件环境下的语义；布局契约 L0–L10：把镜像不变量落成可对账的数字；真机串口路标：证明分页开启与进入高半在真实启动链上成立；反向核对：把机制转成可失败的断言并暴露不可证项 | 无 |

## Ch5 大纲（测试）

各节按「讲什么 / 学会什么 / 代码锚点 / 教学要点」展开；§5.4 附 J1–J4 反向核对与已知边界。

### 5.1 宿主单测

- 讲什么：解析器与装载器的宿主测试覆盖。具体测试：`test_compute_kernel_layout_from_mock_elf` 钉住布局四个量（`kern_phys_base`、`kern_virt_base`、`kern_size`、`entry_point`）；`test_bss_region_is_zeroed_after_load` 逐字节核对 `[0, filesz)` 保留文件字节、`[filesz, memsz)` 清零、`memsz` 之后哨兵不被触碰；`test_parse_ehdr_bad_magic` 等逐种畸形返回对应 `ElfError` 变体；`test_segment_iter_filesz_exceeds_memsz_is_err` 钉住迭代器拒绝路径。边界：宿主只把 `p_paddr` 指向已分配的宿主缓冲区，不覆盖真实物理内存；真实物理地址写入步骤不在宿主测试内，只跑对应的内存缓冲区装载函数 `load_segments_into_buffer`；32 位 `PageSize::None` 臂宿主不可达。
- 学会什么：能说出解析器、装载器两层各证明什么语义，能指出哪一步只由真机链证明；能回答「这条单测失败时哪条不变量被破坏」（例如 `test_bss_region_is_zeroed_after_load` 失败即装载清零语义破坏，而不是链接布局错）。
- 代码锚点：`os/boot-shim/src/loader.rs:test_compute_kernel_layout_from_mock_elf`、`os/boot-shim/src/loader.rs:test_bss_region_is_zeroed_after_load`、`os/libs/minix-elf/src/lib.rs:test_parse_ehdr_bad_magic`、`os/libs/minix-elf/src/lib.rs:test_segment_iter_filesz_exceeds_memsz_is_err`
- 教学要点：先列每层覆盖的语义与代表测试，再用「砍掉装载仿真族只留解析族会怎样」说明边界代价；不把宿主测试读成真机证明。

### 5.2 布局契约 L0–L10（唯一权威清单；L10 仅 x86_64/all 输出）

- 讲什么：L0–L10 的权威清单与各条对账对象：L0 脚本预期表对基址；L1 ELF 类型=EXEC；L2 `e_machine` 与预期架构相符；L3（L3a 至少一个 `PT_LOAD`、L3b 首段 VMA=预期基址、L3c 首段 LMA=物理基址）；L4 所有 `PT_LOAD` 的 `vaddr − paddr` 平移一致；L5 跨距 2 MiB 对齐；L6（L6a 入口=预期入口、L6b `_start` 符号=入口、L6c 入口落在首段内）；L7 引导栈符号存在、跨 64 KiB、栈顶 = `__bss_end`、落在末段；L8 `arch_boot` 符号在镜像；L9 跨距等于共享 `KERN_SIZE`；L10 仅 x86_64 或 `all`（三架构全跑）输出时检查 C 段归属；L0–L10 汇总表在本节，证据行见 §5.4 的反向核对表。失败形态：删掉跨距收口后链接期 `ASSERT` 先失败，若连 `ASSERT` 一起删才轮到 L5 红、真机侧 `plan_kernel_mapping` 落进 `NoKernelPageSize`；L9 与常量不等说明自引导面的期望值与 ELF 实测漂移。边界：L10 只在 x86_64 或 `all` 分支输出；L0–L10 由 CI 的 `kernel-layout-assertions` 作业执行（本地 `run_all.sh` 不调用），引用时以该作业为证据口径。
- 学会什么：能按编号说出每条断言对账什么、失败时哪层证据先红；能写出 L0–L10 的骨架（含 L3a/b/c 与 L6a/b/c 的分工，如 L5 查跨距 2 MiB 对齐、L9 查跨距 = `KERN_SIZE`、L10 查 C 段归属（仅 x86_64 或 `all` 输出）），并能用一条具体失败串解释定位顺序。
- 代码锚点：`os/kernel-image/src/gates.rs:bootface_layout_constants_are_pinned`、`os/kernel-image/src/gates.rs:bootface_bases_match_linker_scripts`、[`check-layout.sh`](os/kernel-image/check-layout.sh)
- 教学要点：先给 L0–L10 表的维度（断言/检查什么/防哪种漂移），用一个具体失败串（跨距不 2 MiB 对齐：链接期 `ASSERT` → L5 红 → 真机落进 `NoKernelPageSize`）讲哪层先红，并补 L9 的两种情形（跨距大于 `KERN_SIZE` 时链接期 `ASSERT` 先红，小于且对齐时只有 L9 红）；强调唯一权威表，不在别处另立口径。

### 5.3 真机门链

- 讲什么：`test-higher-half` 测试内核经完整 `arch_boot` 路径到达 `kmain` 的入口面验证。入口面指 `kmain` 入口处由裸函数抓取 SP、PC、FP 三个寄存器并交给 `kmain_verify` 的验证点；路标按启动阶段排列（进入 `arch_boot` 的 `kernel: v0 enter` → 校验通过的 `kernel: step0 validate ok` → 恒等/高半映射建立的 `kernel: step1+2 mappings ok`），缺哪条路标即卡在哪一步。五项判据与失败形态：`sp_ok` 失败是 SP 不在高半、`sp_aligned` 失败是入口栈对齐破坏（x86_64 查 `RSP ≡ 8 (mod 16)`，aarch64/riscv64 查 `SP ≡ 0 (mod 16)`）、`sp_exact` 失败是入口 SP 不等于派生 `kern_stack_top`（x86_64 为 `sp + 24 == kern_stack_top`，aarch64/riscv64 为 `sp == kern_stack_top`）、`fp_zero` 失败是帧指针未清零；PC 判据按架构不同——x86_64/aarch64 的 `pc_in_image` 要求 PC 落在已装载内核镜像内，riscv64 的 `pc_at_high` 要求 PC 在高半（失败即 `delta` 补偿坏）。边界：x86_64/aarch64 不要求 PC 在高半，低地址进入是预期值，但 PC 仍必须落在已装载镜像内；J3 的映射步骤有宿主断言（`test_boot_flow_identity_and_kernel_map`、`bootstrap_root_installs_step2c_device_windows_as_device`），进入次序仍无独立断言。
- 学会什么：能定义入口面并读串口路标反推启动阶段；能说明三架构判据语义同一、表达式因架构而异：`sp_ok` 都要求 SP 在高半，`sp_aligned` 对 x86_64 查 `RSP ≡ 8 (mod 16)`、对 aarch64/riscv64 查 `SP ≡ 0 (mod 16)`，`fp_zero` 都要求帧指针为 0；`sp_exact` 与 PC 判据也按架构分别给出。
- 代码锚点：`os/qemu-tests/test-kernels/kernel/bootstrap/test-higher-half/src/main.rs:main`、`os/qemu-tests/test-kernels/kernel/bootstrap/test-higher-half-aarch64/src/main.rs:main`、`os/qemu-tests/test-kernels/kernel/bootstrap/test-higher-half-riscv64/src/main.rs:rust_main`、`os/kernel/src/lib.rs:arch_boot`、`os/kernel/src/lib.rs:kmain_verify`
- 教学要点：先讲路标顺序再讲失败定位；用「把 PC 判据统一成只看高半会怎样」说明为何 PC 判据按架构分开（x86_64/aarch64 的测试载体在低地址执行，riscv64 虽从低地址入口，但经 `delta` 补偿后必须落在高半）；强调真机门证明的是这条载体走到 `kmain`，不是任意映射次序都正确。

### 5.4 机制 → 需要证明什么（反向核对表）

- 讲什么：从机制出发列 J1–J4 的可证性对照：J1 平移一致 → 宿主布局测试、L3c/L4 与 `kernel.lds`/`*.ld` 的 `AT()` 一致（部分可证：C 侧 `AT()` 仅静态阅读）；J2 跨距与粒度 → L5/L7/L9/L10 与机制表（M1–M13 行）中的收口/布局断言行（可证；边界：C 侧 `kernel.lds` 的 `_kern_size` 与 Rust 的 `bootface_common::KERN_SIZE`（`0x40_0000`）之间没有跨语言自动断言，只能人工同步）；J3 映射先于进入 → 部分可证：映射步骤有宿主断言（`test_boot_flow_identity_and_kernel_map`、`bootstrap_root_installs_step2c_device_windows_as_device`），进入次序只有代码审查与链尾真机路标；J4 换栈与跳转 → 三架构真机 SP/PC/FP 路标（PC：x86_64/aarch64 落在已装载镜像内、riscv64 在高半）与宿主 trait 签名测试（部分可证）。对照表按「机制（正文位置）→ 需要证明什么（可观测断言）→ 覆盖状态 → 现有证据」四列组织；正文用 M1–M13 给机制行编号（与设计章 M-1–M11 的决策编号不是同一套），具体行见正文 §5.4；部分覆盖项（M1 C 侧 `AT()` 静态阅读、M3 C `head.S` 次序、M7 `p_paddr` 物理写入、M9 到达 `kmain` 无独立断言、M11 寄存器交接行为性无断言）与不可证项（32 位 `PageSize::None` 宿主不可达、坏 FDT 由 QEMU 先拒、Mock 只验签名、`-> !` 时序不可观察）都要写明；门链边界：本地 `run_all.sh` 不调用 `check-layout.sh`，由 CI 的 `kernel-layout-assertions` 作业执行。
- 学会什么：能对任一机制回答「哪个测试或断言能失败、不能证明时缺什么」，并带走一张 J1–J4 → 证据层 → 可证/不可证的对照表，供后续章节引用。
- 代码锚点：`os/boot-shim/src/loader.rs:test_buffer_and_phys_loaders_share_segment_spans`、`os/kernel-image/src/gates.rs:bootface_layout_constants_are_pinned`、`os/kernel/src/lib.rs:test_boot_flow_identity_and_kernel_map`
- 教学要点：先给表头与一行示例（段拷贝 → J1 vaddr−paddr 相等 → 可证：L3c/L4），再用「这个机制有没有能失败的测试？」逐行核对；指出部分覆盖是已登记边界而非未登记缺口，结论里不能用绿门掩盖 J3 进入次序等缺口。
