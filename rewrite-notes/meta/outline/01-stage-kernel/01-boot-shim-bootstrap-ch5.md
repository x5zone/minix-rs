# 01-boot-shim-bootstrap — Ch5 大纲

## 本质 / 大纲原则

测试不是证明代码正确，而是逐条说明四条不变量各自被什么证据支撑、什么证据不能支撑。

## 构件声明

- 章首第一句：前面设计了机制，这一章问的是每条不变量凭什么算被验证。
- 小结声明：需要 —— 证据边界是本章唯一的独立结论，后续不重述。
- 术语候选：宿主测试：可在开发机跑的证据；真机门：需 QEMU/硬件的门
- 失败对照位置：Ch3（失败对照只在设计章；§5.6 的无效证据反例不构成新的失败对照）

## Ch5 大纲

### 5.1 证据矩阵

- 讲什么：设计侧 I1–I4（wire 四类不变量，与正文 §1.2 接收侧同名编号语义不同）各自由哪些测试与门支撑。
- 学会什么：能把一条不变量映射到它的证据。
- 代码锚点：`os/kernel/tests/boot_integration.rs:boot_simulation_full_flow`
- 教学要点：先讲不变量，再讲测试名。

### 5.2 宿主与真机边界

- 讲什么：宿主测试能证明什么、不能证明什么。
- 学会什么：不把绿色测试误读成出版验收。
- 代码锚点：`os/kernel/tests/init_protection_order_pin.rs:protection_store_refresh_load_entry_base_order`
- 教学要点：用边界表而非清单。

### 5.3 机制到证明对象

- 讲什么：每个机制段落对应的证明问题。
- 学会什么：从机制反推需要的测试。
- 代码锚点：`os/libs/minix-boot/src/boot_storage.rs:fill_map_tables`
- 教学要点：一机制一问。

### 5.4 真机门链

- 讲什么：QEMU/真机门在证据链中的位置。
- 学会什么：说明哪些结论只能靠真机。
- 代码锚点：`os/kernel/src/lib.rs:kmain`
- 教学要点：不展开硬件细节。

### 5.5 缺口与关闭

- 讲什么：已知证据缺口如何登记与关闭。
- 学会什么：区分“未测”与“已证明不可测”。
- 代码锚点：`os/kernel/tests/store_before_alloc_pin.rs:kernel_entries_store_before_any_page_allocation`
- 教学要点：用状态而非叙述。

### 5.6 反例与边界

- 讲什么：恒真测试、只调用不断言、错把宿主当真机的三类失败。
- 学会什么：识别无效证据。
- 代码锚点：`os/boot-shim/tests/ebs_boundary_audit.rs:pairing_audit_detects_an_injected_violation`
- 教学要点：只讲有学习价值的反例。

## 审查

三架构: 无（本章是测试章，不引入新机制；真机门只验证前四章既有的语义，不产生架构差异）。
大纲必须过 instructional-outline + editor-outline + reader-b 三份 3/3；
`INPUT-SHA256` 等于大纲 sha。
