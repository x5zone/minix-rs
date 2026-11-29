# 01-boot-shim-bootstrap — Ch3&&Ch4 大纲

## 本质 / 大纲原则

C 侧靠调用顺序维持的交接约定，在 Rust 侧变成类型约束：字段私有的 `KernelInfo` 只能由唯一构造函数产生。机制差异留在架构层，通用层只看见 OS 语义。

## 构件声明

- 章首第一句：前面已经知道“必须复制、必须带来源”，这一章回答用什么结构让这些要求无法被绕过。
- 小结声明：需要 —— 设计取舍与否决理由是第 4 章实现的输入，后续不重述。
- 术语候选：发送视图：借用而非拥有的交接数据视图；wire：跨镜像传递的字节表示；门链：按序执行的校验组合
- 失败对照位置：Ch3.8

## Ch3 大纲（设计决策）

### 3.1 协议换代

- 讲什么：固件接口替换 Multiboot，架构层与通用层分工。
- 学会什么：说明为什么机制差异不能进入通用层。
- 代码锚点：`os/libs/minix-boot/src/boot_storage.rs:BootReport`
- 教学要点：先讲分工，再看字段。

### 3.2 按值交接与字段台账

- 讲什么：私有字段、唯一构造入口、C 字段逐项去向。
- 学会什么：用字段台账判断一个新字段该不该进交接结构。
- 代码锚点：`os/libs/minix-boot/src/kernel_info.rs:KernelInfo`
- 教学要点：用表格代替逐字段叙述。

### 3.3 两张内存表与来源记录

- 讲什么：可用表与保留表的语义差别，来源字段如何承载 I2。
- 学会什么：解释“未预过滤”为什么是正确语义。
- 代码锚点：`os/libs/minix-boot/src/kernel_info.rs:KernelInfo`
- 教学要点：先讲语义差别，再看表结构。

### 3.4 bootstrap 区间与分配器换手

- 讲什么：启动期 arena 的唯一交棒点，机制字段为何不进 wire。
- 学会什么：说明 I3 如何成为所有权问题。
- 代码锚点：`os/kernel/src/boot_alloc.rs:init_boot_pt_alloc`
- 教学要点：把换手画成时间线。

### 3.5 取件抽象与依赖方向

- 讲什么：两种文件来源背后的同一“给一段字节”语义。
- 学会什么：判断依赖方向是否单向。
- 代码锚点：`os/libs/minix-boot/src/boot_storage.rs:BootReport`
- 教学要点：先讲语义，再讲 trait。

### 3.6 五条生产路径与发送侧

- 讲什么：五类来源如何汇成一份发送视图。
- 学会什么：解释借用为何不跨构造。
- 代码锚点：`os/libs/minix-boot/src/boot_storage.rs:BootReport`
- 教学要点：用生命周期图说明边界。

### 3.7 所有权与校验门链

- 讲什么：版本、长度、布局、来源四道检查的顺序与互斥。
- 学会什么：说明 I4 为何不能由 I1-I3 代替。
- 代码锚点：`os/libs/minix-boot/src/kernel_info.rs:KernelInfo`
- 教学要点：按失败形态逐道讲。

### 3.8 失败对照

- 讲什么：三类有学习价值的失败反例——发送侧只传指针（违反 I1）、接收侧不看 authority（违反 I2）、先消费再校验（违反 I4）；与正文 §3.8 实际交付同名同序。
- 学会什么：把每类反例对位到被违反的不变量与正确做法。
- 代码锚点：`os/libs/minix-boot/src/kernel_info.rs:KernelInfo`
- 教学要点：只讲有学习价值的反例；另附一句被否决的“boot-shim 与内核并成一个 UEFI 二进制”。

## Ch4 大纲（实现）

### 4.1 入口与调用链

- 讲什么：UEFI/DTB 路径到 `KernelInfo` 的调用顺序。
- 学会什么：指出与 C 侧入口的对应与差异。
- 代码锚点：`os/kernel/src/lib.rs:kmain`
- 教学要点：先给链，再讲细节。

### 4.2 UEFI 路径九个动作

- 讲什么：每个动作的产出、归属与失手现象。
- 学会什么：按产出归属定位责任层。
- 代码锚点：`os/libs/minix-boot/src/boot_storage.rs:BootReport`
- 教学要点：用四列表替代流水账。

### 4.3 取件函数与两种来源

- 讲什么：机制差异收在 trait 后面。
- 学会什么：判断新来源该改哪一层。
- 代码锚点：`os/libs/minix-boot/src/boot_storage.rs:BootReport`
- 教学要点：先展示共用部分。

### 4.4 发送视图与接收构造

- 讲什么：`BootReport<'_>` 到 `KernelInfo` 的真实字段对照。
- 学会什么：解释 `'static` 切片背后的 wire + arena 机制。
- 代码锚点：`os/libs/minix-boot/src/kernel_info.rs:KernelInfo`
- 教学要点：纠正“一次结构拷贝”的误解。

### 4.5 六个落地区

- 讲什么：结果落到哪六处，新增字段如何对账。
- 学会什么：用落地区清单审查字段。
- 代码锚点：`os/libs/minix-boot/src/kernel_info.rs:KernelInfo`
- 教学要点：表格化。

### 4.6 arena 与换手落地

- 讲什么：交棒点唯一的代码形态。
- 学会什么：识别双重所有权。
- 代码锚点：`os/kernel/src/boot_alloc.rs:init_boot_pt_alloc`
- 教学要点：对照 Ch3 的时间线。

### 4.7 与 C 函数落点对照

- 讲什么：两侧回答同一组问题的不同实现。
- 学会什么：避免把机制差异当语义差异。
- 代码锚点：`minix3/minix/kernel/main.c:cstart`
- 教学要点：先语义后机制。

### 4.8 Direct Map 概念入口

- 讲什么：交接后物理区间如何成为可访问地址。
- 学会什么：知道本篇止于何处。
- 代码锚点：`os/kernel/src/lib.rs:kmain`
- 教学要点：不展开映射机制。

### 4.9 反例与边界

- 讲什么：顺序打乱、借用逃逸、双重交棒的后果。
- 学会什么：把 Ch3 失败形态落到代码。
- 代码锚点：`os/libs/minix-boot/src/kernel_info.rs:KernelInfo`
- 教学要点：只给具体反例。

## 审查

大纲必须过 instructional-outline + editor-outline + reader-b 三份 3/3；
`INPUT-SHA256` 等于大纲 sha。冻结后正文据以撰写。
