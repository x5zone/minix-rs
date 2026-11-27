# 09-vm-boot-protocol — Ch3&&Ch4 大纲

## 本质 / 大纲原则

C 的十几次取数与两段分派在 Rust 侧被重组成六条决策：一页契约、A1/A2 双核验、两段分派并一张 match、SETADDRSPACE 五步重写、恒等窗口一次性清单、逐件处置表；三架构实现各异而语义同一。

## 构件声明

- 章首第一句：本篇从「十几次取数为什么要压成一页契约」出发，追问每条决策守住了什么不变量。
- 小结声明：需要 —— 六条决策与处置表是后续测试覆盖与诊断映射的总纲。
- 术语候选：VmBootHandoff；A1 采纳；A2 核验；恒等窗口清单；处置表
- 失败对照位置：Ch3（VM 启动路由的架构演进取舍）

## Ch3 大纲（Rust 设计决策）

### 3.1 一页契约取代十几次取数

- 讲什么：`VmBootHandoff` 的字段与生成/消费边界。
- 学会什么：能说明契约为何压成一页。
- 代码锚点：`os/servers/vm/src/boot.rs:fn read_boot_params`
- 教学要点：用漏传一项的失败对照说明必要性。

### 3.2 A1 采纳与 A2 凭证核验

- 讲什么：根页采纳与扣减凭证的核验。
- 学会什么：能说出两条核验各挡住什么错。
- 代码锚点：`os/servers/vm/src/boot.rs:fn reconcile`（A2 凭证四条断言）与 `os/servers/vm/src/boot.rs:fn read_boot_params`（A1 采纳的取数序列）
- 教学要点：先讲规则再讲拒绝路径。

### 3.3 VmCtlParam 两段分派并一张 match

- 讲什么：子命令的类型化分派。
- 学会什么：能说明穷尽性如何被保证。
- 代码锚点：`os/servers/vm/src/vm_server.rs:fn run_installed`
- 教学要点：用漏分支的失败对照说明取舍。

### 3.4 SETADDRSPACE 五步重写

- 讲什么：五步在 Rust 侧的对应关系。
- 学会什么：能复述每步的新落点。
- 代码锚点：`os/servers/vm/src/vm_server.rs:struct VmServer`
- 教学要点：与 §2.1 五步对位。

### 3.5 恒等窗口移交

- 讲什么：从 per-space 协议到一次性清单。
- 学会什么：能说明清单为何只需一次。
- 代码锚点：`os/servers/vm/src/boot.rs:fn reconcile`
- 教学要点：用 per-space 重复注册的代价说明取舍。

### 3.6 处置表

- 讲什么：C 协商面每件东西的去留。
- 学会什么：能双向检索废弃与存活。
- 代码锚点：`os/servers/vm/src/vm_server.rs:fn boot_route`
- 教学要点：以表收束，不新增事实。

## Ch4 大纲（实现详解）

### 4.1 交接页的消费序列

- 讲什么：字段的消费次序与核验点。
- 学会什么：能按序列复述消费。
- 代码锚点：`os/servers/vm/src/boot.rs:fn read_boot_params`
- 教学要点：逐段对应设计决策。

### 4.2 dispatch_vmctl 走查

- 讲什么：两段分派的实际路径。
- 学会什么：能定位某子命令的落点。
- 代码锚点：`os/servers/vm/src/vm_server.rs:fn run_installed`
- 教学要点：与 §3.3 对位。

### 4.3 vmctl_set_addr_space 逐步

- 讲什么：五步的代码级顺序。
- 学会什么：能按步号复述。
- 代码锚点：`os/servers/vm/src/vm_server.rs:struct VmServer`
- 教学要点：与 §2.1 五步对位。

### 4.4 exec_bootproc 与 init()

- 讲什么：VM 侧装载和四形启动路由。
- 学会什么：能解释冷/温启动的分流。
- 代码锚点：`os/servers/vm/src/vm_server.rs:fn boot_route`
- 教学要点：点明 `[ARCH: V20-P1-1]` 实现各异、语义同一。

### 4.5 identity_windows 与 kern_ident 消费

- 讲什么：一次性清单的消费点。
- 学会什么：能定位恒等窗口的注册处。
- 代码锚点：`os/servers/vm/src/boot.rs:fn reconcile`
- 教学要点：与 §3.5 对位。
