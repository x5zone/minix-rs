# 02-higher-half-kernel — Ch6 大纲

## 本质 / 大纲原则

Ch6 不引入新的实现机制，而是把前五章的症状、可疑落点与复核手段编成一张可执行的分诊表：每个现象先按「哪个故障时刻、哪一层」分类，再给出一条能证伪假设的命令；失败现场用一个具体误判（把高半取指失败直接归因于 `AT()`）说明静态布局与映射层必须依次排除。

三架构: Ch6 §6.1/§6.2 的排查路径按三架构给出各自的 L4 平移量与 GDB PC/SP 读数（x86_64、aarch64、riscv64 见表与命令注释）；三层排查顺序语义同一、具体读数因架构而异。

## 构件声明

| Ch | 章首第一句 | 小结 | 术语候选 | 失败对照 |
|---|---|---|---|---|
| Ch6 | 启动失败的现场往往只剩几行串口输出，诊断的目标是从有限路标反推是哪一步的契约被破坏。 | 需要 —— 先静态布局、再动态异常、最后 GDB 读值的三层顺序，是把症状转成可证伪假设的复用入口。 | 故障地址：QEMU 异常日志里回答「哪个地址不可访问」的读数；恒等映射移除：区分三个故障时刻的关键现象；LMA 重叠：链接期即可排除的段内容错位根因；临时打印：复现串口日志前必须过滤的噪声 | 无 |

## Ch6 大纲（诊断）

### 6.1 症状 → 怀疑对象 → 确认命令

- 讲什么：按可观察症状组织分诊表：取指失败先看故障地址落在低半还是高半，前者怀疑恒等映射被移除或从未建立（核对该架构 `higher_half.rs` 的跳转目标算式），后者怀疑高半映射范围不足（不是 `AT()`——`AT()` 只改 `p_paddr`）；段内容错位先看多个 `PT_LOAD` 的 `p_paddr` 是否相同（现行 GNU ld 会在链接期拒绝 LMA 重叠）；进入 `kmain` 后数据损坏或首次压栈即缺页，分别怀疑栈未切换与 `kern_stack_top` 派生错误；`NoKernelPageSize` panic 怀疑镜像跨距不是大页粒度的整数倍；栈回溯异常怀疑帧指针链终止点缺失；模块错位怀疑 `MODULE_NAMES` 与 `BOOT_MODULE_PROC_NRS` 的契约被破坏。诊断注记单列：`kernel: preA rdi=…` 临时打印与 `kernel: arch_boot entered` 不是正式路标，按噪声过滤；旧日志里的 `0x1ddda2ee` 只用于识别旧实现。
- 学会什么：能从一行串口或异常日志选出怀疑对象与下一条确认命令；能分清「分页开启后立刻」「恒等映射被移除时」「首次切地址空间后」三个故障时刻，不把所有取指失败都归成同一原因。
- 代码锚点：`os/kernel/src/arch/x86_64/higher_half.rs:jump_to_kmain`、`os/kernel/src/arch/riscv64/higher_half.rs:jump_to_kmain`、`os/kernel/src/boot_policy.rs:NoKernelPageSize`、`os/libs/minix-boot/src/kernel_info.rs:MODULE_NAMES`
- 教学要点：先给分诊表的三列含义，再用「把高半取指失败直接归因于 `AT()`」的反例说明先排除静态布局再查映射层；强调临时打印不是正式路标。

### 6.2 可复制命令

- 讲什么：五组可复制命令与各自判据：第一组 `readelf -hW`/`readelf -lW` 查 ELF 类型、入口与 LOAD 行的 VMA/LMA 差；第二组 `grep -c ': AT('` 核对三份脚本各 4 条（放宽成 `AT(` 会把注释算进来）与两条 `printf` 常量；第三组 `check-layout.sh x86_64|aarch64|riscv64|all` 看 L0–L10 的 `PASS`/`FAIL` 与退出码 0/1/2；第四组 `run_qemu.sh` 看 `### TEST_RESULT:`、`FAIL:` 行与 `qemu_int.log` 的 `check_exception`，并区分 x86_64/aarch64 的 `INFO: PC not at high address` 参考信息；第五组 GDB 远程调试断在 `kmain`，读 `$pc`/`$sp`（riscv64 `$pc` = `nm` 值 + `delta`）确认跳转与切栈都已生效。失败现场：按「静态布局 → 动态异常 → GDB 读值」顺序排除，先跑 `check-layout.sh all` 与 `readelf -lW` 给出布局级与单段读数。
- 学会什么：能独立复算五组读数并解释关键行格式（如 L4 的 `PASS` 行与退出码 0/1/2），能按架构替换 L4 平移量和 GDB 寄存器名，不拿 x86_64 读数套另外两个架构。
- 代码锚点：`os/kernel-image/check-layout.sh:check_arch`、`os/kernel-image/check-layout.sh:check`、`os/kernel-image/src/gates.rs:bootface_layout_constants_are_pinned`、`os/kernel/src/lib.rs:kmain_verify`
- 教学要点：先讲每组命令回答哪一层的问题，再讲判据与失败样式；把「先静态、后动态」的复算顺序写成固定流程，避免把映射问题误判成链接问题。
