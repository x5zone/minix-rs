# 12-ipc-core — Ch3&&Ch4 大纲

## 本质 / 大纲原则

C 的六原语在 Rust 侧被重组成零堆侵入式 FIFO、结构化死锁返回、形状差异化的 outcome、拷贝边界与处置表；三架构实现各异而语义同一。

## 构件声明

- 章首第一句：本篇从「消息中转为什么要零堆」出发，追问每条决策守住了什么不变量。
- 小结声明：需要 —— 五条决策与处置表是后续测试覆盖与诊断映射的总纲。
- 术语候选：侵入式 FIFO；结构化返回；IpcOutcome；拷贝边界；处置表
- 失败对照位置：Ch3（IPC 形状差异的取舍处）

## Ch3 大纲（Rust 设计决策）

### 3.1 IpcEngine 与侵入式 FIFO

- 讲什么：零堆消息中转的结构。
- 学会什么：能说明侵入式节点为何省分配。
- 代码锚点：`os/kernel/src/ipc.rs:impl IpcEngine::send`
- 教学要点：用分配失败的失败对照说明必要性。

### 3.2 detect_deadlock 结构化返回

- 讲什么：从整数到结构化返回。
- 学会什么：能区分检测结论的种类。
- 代码锚点：`os/kernel/src/ipc.rs:fn detect_deadlock`
- 教学要点：用误判的代价说明取舍。

### 3.3 send/receive/notify 形状差异

- 讲什么：`IpcOutcome` 与 IPC 状态编码。
- 学会什么：能按 outcome 判断下一步。
- 代码锚点：`os/kernel/src/ipc.rs:enum IpcOutcome`
- 教学要点：先讲形状差异再讲编码。

### 3.4 delivermsg 与拷贝边界

- 讲什么：`KernelUserCopy` 与受控引注。
- 学会什么：能说明拷贝发生在哪一侧。
- 代码锚点：`os/kernel/src/ipc.rs:impl IpcEngine::send`
- 教学要点：用越界拷贝的失败对照说明边界。

### 3.5 处置表

- 讲什么：C IPC 面每件东西的去留。
- 学会什么：能双向检索废弃与存活。
- 代码锚点：`os/kernel/src/ipc.rs:enum IpcOutcome`
- 教学要点：以表收束，不新增事实。

## Ch4 大纲（实现详解）

### 4.1 IpcEngine send/receive 走查

- 讲什么：交付与排队的代码级顺序。
- 学会什么：能按步骤复述交付。
- 代码锚点：`os/kernel/src/ipc.rs:impl IpcEngine::send`
- 教学要点：逐段对应设计决策。

### 4.2 detect_deadlock 走查

- 讲什么：检测实现与返回路径。
- 学会什么：能复述检测规则。
- 代码锚点：`os/kernel/src/ipc.rs:fn detect_deadlock`
- 教学要点：与 §2.2 对位。

### 4.3 notify/SENDA/delivermsg 走查

- 讲什么：通知与延迟拷贝的落点。
- 学会什么：能定位某原语的实现。
- 代码锚点：`os/kernel/src/ipc.rs:struct KernelUserCopy`
- 教学要点：与 §2.5/§2.7 对位。

### 4.4 KERNINFO 臂与 IPCNAME

- 讲什么：特殊臂与名字表的 Rust 对位。
- 学会什么：能说明特殊臂为何单列。
- 代码锚点：`os/kernel/src/ipc.rs:impl IpcEngine::do_ipc`
- 教学要点：与 §2.1/§2.7 对位。
