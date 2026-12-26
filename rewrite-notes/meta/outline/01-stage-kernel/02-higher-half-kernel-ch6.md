# 02-higher-half-kernel — Ch6 大纲

## 本质 / 大纲原则

Ch6 不引入新的实现机制，而是把前五章的症状、可疑落点与复核手段编成一张可执行的分诊表：每个现象先按「哪个故障时刻、哪一层」分类，再给出一条能证伪假设的命令；失败现场用一个具体误判（把高半取指失败直接归因于 `AT()`）说明静态布局与映射层必须依次排除。

三架构: Ch6 §6.2 的命令注释给出三架构各自的 L4 平移量与 GDB PC/SP 读数（x86_64、aarch64、riscv64）；三层排查顺序语义同一、具体读数因架构而异。

## 构件声明

| Ch | 章首第一句 | 小结 | 术语候选 | 失败对照 |
|---|---|---|---|---|
| Ch6 | 启动失败的现场往往只剩几行串口输出，诊断的目标是从有限路标反推是哪一步的契约被破坏。 | 需要 —— 先静态布局、再动态异常、最后 GDB 读值的三层顺序，是把症状转成可证伪假设的复用入口。 | 故障地址：QEMU 异常日志里回答「哪个地址不可访问」的读数；恒等映射移除：区分故障时刻的关键现象；LMA 重叠：链接期即可排除的段内容错位根因；正式路标：判断启动停在哪个阶段的三条有序输出 | 无 |

## Ch6 大纲（诊断）

### 6.1 症状 → 怀疑对象 → 确认命令

- 讲什么：分诊表按「症状（含故障时刻）→ 怀疑对象 → 确认动作（指向 §6.2 命令组）」组织：① 取指失败且故障地址在低半（故障时刻三选一：分页开启后立刻／恒等映射被移除时／首次切地址空间后；三个时刻的区分回指 §4.3、§4.4 riscv64 `delta` 反例与 §2.3/§2.4 的 C 侧对照）——怀疑恒等映射被移除而 PC 仍在低半，或恒等映射从未建立；确认命令为 §6.2 第四组异常日志与第五组 GDB/跳转算式核对。② 取指失败且故障地址在高半（分页开启后立刻）——怀疑高半映射未建立或范围不足（不是 `AT()`，`AT()` 只改 `p_paddr`）；确认命令为 §6.2 第一组 `readelf -lW` 与第三组 `check-layout.sh` 的 L3b/L5/L9，核对 `arch_boot_impl` 的 Step 2。③ 段内容像另一段（链接期）——怀疑 `AT()` 与 LMA 重叠（现行 GNU ld 在链接期拒绝）；确认命令为 §6.2 第一组的 `p_paddr`/LMA 重叠比对。④ 进入 `kmain` 后数据损坏或首次压栈即缺页——分别怀疑栈未切换与 `kern_stack_top` 派生错误；确认命令为 §6.2 第四/五组的 SP 读数。⑤ 分页未开就 panic `no kernel page size satisfies the layout`（分页开启前）——怀疑镜像跨距不是大页粒度整数倍，或虚拟/物理基址未按大页对齐；确认命令为 §6.2 第一/三组的跨距与 L0/L3b/L3c/L5/L9。⑥ 栈回溯异常——怀疑帧指针链终止点缺失；确认命令为 §6.2 第四/五组并对照 §5.3 的 `fp_zero`。⑦ 模块字节或名称错位——怀疑 `MODULE_NAMES` 与 `BOOT_MODULE_PROC_NRS` 契约被破坏；确认动作是比对两侧常量（01 篇 4.4 节）。诊断注记：x86_64 直核入口在 `arch_boot_finish` 之前打印 `kernel: arch_boot entered`，是入口标记，不属于 §5.3 的三条阶段路标；复现串口日志时按阶段路标读进度。
- 学会什么：能从一行串口或异常日志选出怀疑对象与下一条确认命令；能按故障地址与日志位置区分分页开启后立刻、恒等映射移除、首次切地址空间后三类时刻，不把所有取指失败都归成同一原因。
- 代码锚点：`os/kernel/src/arch/x86_64/higher_half.rs:jump_to_kmain`、`os/kernel/src/arch/aarch64/higher_half.rs:jump_to_kmain`、`os/kernel/src/arch/riscv64/higher_half.rs:jump_to_kmain`、`os/kernel/src/boot_policy.rs:NoKernelPageSize`、`os/libs/minix-boot/src/kernel_info.rs:MODULE_NAMES`、`os/libs/minix-boot/src/kernel_info.rs:derive_kern_stack_top`
- 教学要点：先给分诊表的三列含义与故障时刻标签，再用「把高半取指失败直接归因于 `AT()`」的反例说明先排除静态布局再查映射层；三个时刻分别以故障地址、出现时机与日志位置区分（分页开启后立刻、映射切换后、首次切地址空间后，回指 §4.3/§4.4 与 §2.3/§2.4）。

### 6.2 可复制命令

- 讲什么：五组可复制命令各自给出目标工件、命令与预期读数：第一组对目标 ELF（如 `os/target/x86_64-unknown-none/release/kernel`，其他架构替换路径）跑 `readelf -hW`/`readelf -lW`，查 `Type: EXEC`、入口地址与所有 `LOAD` 行 VMA/LMA 差一致，并比对各 `LOAD` 行 LMA 是否重叠；第二组对三份链接脚本跑 `grep -c ': AT(' os/kernel-image/*.ld` 得各 4 条（放宽成 `AT(` 会把注释算进来），并另跑两条不读链接脚本的 `printf` 常量计算（输入取自 C 侧基址 `0xF0400000` 与页大小 `0x400000`）：`printf '%d\n' $((0xF0400000 / 0x400000))`（输出 `961`）与 `printf '0x%x\n' $((0xF0400000 - 0x00400000))`（输出 `0xf0000000`）；第三组跑 `bash os/kernel-image/check-layout.sh all`（参数取 `[x86_64|aarch64|riscv64|all]` 之一）核对 L0–L9（`x86_64`/`all` 另跑 L10），看 `PASS`/`FAIL` 行与退出码 0/1/2；第四组跑 `os/qemu-tests/run_qemu.sh x86_64 <test-efi>` 看 `### TEST_RESULT:`、`qemu_int.log` 的 `check_exception` 与 `FAIL:` 行——三架构共有 `SP not at high address`、`SP not at the derived kernel stack top`、`SP not at the architecture's entry alignment`、`FP not zero`，x86_64/aarch64 另有 `PC outside the loaded kernel image`，riscv64 另有 `PC not at high address (riscv64 delta path broken)`，源码没有 `INFO` 输出行、FAIL 只在失败分支打印；第五组用完整 GDB 流程（`qemu-system-riscv64 ... -s -S`、`gdb-multiarch <工件>`、`target remote :1234`、`break *<高半地址>`、`continue`、`print/x $pc` 与 `print/x $sp`，x86_64 用 `$rip`/`$rsp`）确认跳转与切栈：riscv64 测试载体链接在低地址（`nm` 值为 `0x80200144`），直核入口通路（低地址入口）的 `la` 先取到低地址，再加 `delta` 得跳转后 `$pc = 0x80200144 + delta = 0xffffffc000200144`（高半 VMA）；生产镜像的 `nm` 值本身就是高半 VMA，不另加 `delta`，恒等窗口内的低半读数满足 `低半值 + delta = 高半 VMA`。失败现场：按「静态布局 → 动态异常 → GDB 读值」顺序排除，先跑 `check-layout.sh all` 与 `readelf -lW` 给出布局级与单段读数。
- 学会什么：能独立复算五组读数并解释关键行格式（如 L4 的 `PASS` 行与退出码 0/1/2），能按架构替换 L4 平移量和 GDB 寄存器名，不拿 x86_64 读数套另外两个架构；能根据 `FAIL:` 行与架构归属读出五条入口判据中哪一条失败。
- 代码锚点：`os/kernel-image/check-layout.sh:check_arch`、`os/kernel-image/check-layout.sh:check`、`os/kernel-image/src/gates.rs:bootface_layout_constants_are_pinned`、`os/kernel/src/lib.rs:kmain_verify`
- 教学要点：先给每组命令的关键行与读法（`readelf` 的地址差、L4 的 `PASS` 行与退出码、`FAIL:` 行与架构归属、GDB 的 `$pc`/`$sp` 对照 `kern_stack_top`），再讲各组回答哪一层的问题；三层顺序一句话带过，重点放在判据与失败样式。
