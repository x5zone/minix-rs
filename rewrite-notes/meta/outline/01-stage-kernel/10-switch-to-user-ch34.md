# 10-switch-to-user — Ch3&&Ch4 大纲

## 本质 / 大纲原则

C 的汇聚点循环在 Rust 侧被重组成五条决策：`-> !` 与持锁见证、首次分派合并、KCALL_RESUME 循环侧重派、finish_and_restore 步骤化与 BKL 释放点、三条恢复形态；三架构实现各异而语义同一。

## 构件声明

- 章首第一句：本篇从「无返回类型为什么能证明汇聚点」出发，追问每条决策守住了什么不变量。
- 小结声明：需要 —— 五条决策与处置表是后续测试覆盖与诊断映射的总纲。
- 术语候选：`-> !`；持锁见证；KCALL_RESUME；BKL 释放点；恢复三形态
- 失败对照位置：Ch3（恢复形态的架构演进取舍处）

## Ch3 大纲（Rust 设计决策）

### 3.1 汇聚点的类型化

- 讲什么：`-> !` 与持锁见证。
- 学会什么：能说明类型如何代替注释证明不变量。
- 代码锚点：`os/kernel/src/lib.rs:fn switch_to_user`
- 教学要点：用「返回即违约」的失败对照说明必要性。

### 3.2 首次分派合并进每次分派

- 讲什么：冷启动特例并入通用路径。
- 学会什么：能说明合并减少了什么状态。
- 代码锚点：`os/kernel/src/lib.rs:fn scheduler_loop`
- 教学要点：用两条路径的分叉代价说明取舍。

### 3.3 KCALL_RESUME 循环侧重派

- 讲什么：被挂起内核调用在循环侧重派。
- 学会什么：能说明为何不在 IPC 侧重派。
- 代码锚点：`os/kernel/src/lib.rs:fn scheduler_loop`
- 教学要点：与 09 篇 §2.3 对端呼应。

### 3.4 finish_and_restore 步骤化与 BKL 释放点

- 讲什么：七步序列与锁释放的精确位置。
- 学会什么：能说明释放过早/过晚各坏在哪。
- 代码锚点：`os/kernel/src/lib.rs:fn finish_and_restore`
- 教学要点：用失败对照锁定释放点。

### 3.5 处置表

- 讲什么：C 循环面每件东西的去留。
- 学会什么：能双向检索废弃与存活。
- 代码锚点：`os/arch/src/arch/trap_style.rs:enum TrapStyle`
- 教学要点：以表收束，不新增事实。

## Ch4 大纲（实现详解）

### 4.1 scheduler_loop 逐阶段走查

- 讲什么：循环各阶段的代码级顺序。
- 学会什么：能按阶段复述循环。
- 代码锚点：`os/kernel/src/lib.rs:fn scheduler_loop`
- 教学要点：逐段对应设计决策。

### 4.2 finish_and_restore 七步

- 讲什么：七步的实际顺序与页错误失效点。
- 学会什么：能按步号复述恢复。
- 代码锚点：`os/kernel/src/lib.rs:fn finish_and_restore`
- 教学要点：与 09 篇 §4.2 的 invlpg 交接对位。

### 4.3 idle 与 pick_and_bill

- 讲什么：空闲与选人计时的落地。
- 学会什么：能定位闲置路径的落点。
- 代码锚点：`os/kernel/src/sched.rs:fn pick_proc`
- 教学要点：与 §2.2/§2.3 对位。

### 4.4 恢复的三形态

- 讲什么：FullContext/FastSyscall/None 三形态。
- 学会什么：能说明各形态对应的入口路径。
- 代码锚点：`os/arch/src/arch/trap_style.rs:enum ReturnSequence`（与 `fn return_sequence`；三形态是它的两个变体加 `None`，不是 TrapStyle 的变体集合）
- 教学要点：点明实现各异、语义同一。
