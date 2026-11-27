# 08-system-init-boot-finish — Ch3&&Ch4 大纲

## 本质 / 大纲原则

C 的运行时分发表与十二拍收尾在 Rust 侧被重组成六条决策：编译期穷尽、Phase A–F 重排、两个全局、bsp_finish_booting 参数化与前置钩子、bootstrap 内存扣减账、逐件处置表；三架构实现各异而语义同一。

## 构件声明

- 章首第一句：本篇从「运行时装配为什么要改成编译期穷尽」出发，追问每条决策守住了什么不变量。
- 小结声明：需要 —— 六条决策与处置表是后续测试覆盖与诊断映射的总纲。
- 术语候选：编译期穷尽；Phase A–F；扣减账；前置钩子；处置表
- 失败对照位置：Ch3（收尾架构演进的取舍处）

## Ch3 大纲（Rust 设计决策）

### 3.1 分发表的归宿

- 讲什么：运行时装配改为编译期穷尽。
- 学会什么：能说明穷尽性如何被类型保证。
- 代码锚点：`os/kernel/src/lib.rs:fn init_post_and_memory`
- 教学要点：用漏装一项的失败对照说明必要性。

### 3.2 收尾骨架重排

- 讲什么：Phase A–F 与 C 直线收尾的对位。
- 学会什么：能说出重排守住的次序不变量。
- 代码锚点：`os/kernel/src/lib.rs:fn init_proc_and_boot`（Phase C/D）与 `os/kernel/src/lib.rs:fn switch_to_user`（Phase F 终点）
- 教学要点：先讲 C 次序再讲 Rust 重排。

### 3.3 两个全局的保留与修正

- 讲什么：哪些全局保留、哪些被修正。
- 学会什么：能定位某全局的读写点。
- 代码锚点：`os/kernel/src/lib.rs:fn bsp_finish_booting`
- 教学要点：用读者反推保留理由。

### 3.4 bsp_finish_booting 的形状

- 讲什么：发散、参数化与前置钩子。
- 学会什么：能解释钩子为何先于主序列。
- 代码锚点：`os/kernel/src/lib.rs:fn bsp_finish_booting`
- 教学要点：点明实现各异、语义同一。

### 3.5 bootstrap 内存的最终归宿

- 讲什么：一条 `add_memmap` 与一本扣减账的取舍。
- 学会什么：能说明为何不直接归还。
- 代码锚点：`os/kernel/src/vm_handoff.rs:fn classify`
- 教学要点：用双写边界的失败对照说明扣减账。

### 3.6 处置表

- 讲什么：C 收尾段每件东西的去留。
- 学会什么：能双向检索废弃与存活。
- 代码锚点：`os/kernel/src/lib.rs:fn switch_to_user`
- 教学要点：以表收束，不新增事实。

## Ch4 大纲（实现详解）

### 4.1 kmain Phase A–F 骨架

- 讲什么：骨架与全链时序。
- 学会什么：能定位 Phase F 的调用点。
- 代码锚点：`os/kernel/src/lib.rs:fn switch_to_user`
- 教学要点：逐段对应设计决策。

### 4.2 A2 分类点走查

- 讲什么：`vm_handoff::classify` 的判定路径。
- 学会什么：能复述分类规则。
- 代码锚点：`os/kernel/src/vm_handoff.rs:fn classify`
- 教学要点：先讲规则再讲边界。

### 4.3 announce 与 kerninfo

- 讲什么：kinfo 的用户态投影与写入点。
- 学会什么：能说明哪些字段必须投影。
- 代码锚点：`os/kernel/src/kerninfo.rs:fn kerninfo_page_phys`
- 教学要点：与 §3.3 全局取舍对位。

### 4.4 system_init 的 Rust 表达

- 讲什么：Phase E 的空与 enum 的满。
- 学会什么：能解释「空阶段」为何仍保留。
- 代码锚点：`os/kernel/src/lib.rs:fn init_post_and_memory`
- 教学要点：用结构完整性说明取舍。

### 4.5 Phase F 前置

- 讲什么：守卫回收与 SMP 接线。
- 学会什么：能定位前置钩子的落点。
- 代码锚点：`os/kernel/src/lib.rs:fn init_smp_state`
- 教学要点：与 §3.4 钩子设计对位。

### 4.6 bsp_finish_booting 逐步走查

- 讲什么：Step -1 到 9 的实际顺序。
- 学会什么：能按步号复述收尾动作。
- 代码锚点：`os/kernel/src/lib.rs:fn bsp_finish_booting`
- 教学要点：与 §2.3 十二拍对位。
